import json
from pathlib import Path

import pandas as pd
import streamlit as st

from benchmark import run as run_benchmark
from main import Engine
from modules.preprocessing import create_chunks, load_documents
from modules.prompts import STRATEGIES


st.set_page_config(page_title="VeriPrompt AI", layout="wide")
st.title("VeriPrompt AI")
st.caption("Claim-level fact checking and prompt evaluation")

with st.sidebar:
    demo = st.checkbox("Offline fixture mode", value=True)
    folder = st.text_input("Corpus directory", "tests/fixtures")
    page = st.radio("Page", ["Knowledge base", "Fact checker", "Prompt comparison", "Evaluation analytics"])


@st.cache_resource
def engine(demo_mode: bool, folder_path: str):
    return Engine(demo_mode, folder_path)


def corpus_valid(folder_path: str) -> bool:
    path = Path(folder_path)
    if not path.exists() or not path.is_dir():
        st.error(f"Corpus directory not found: `{folder_path}`")
        return False
    supported = [p for p in path.iterdir() if p.is_file() and p.suffix.lower() in {".txt", ".md", ".pdf"}]
    if not supported:
        st.error(f"No .txt, .md, or .pdf documents found in `{folder_path}`")
        return False
    return True


if demo:
    st.info("Offline fixture mode: local retrieval and rule-based verification are enabled. It does not call an LLM.")

if not corpus_valid(folder):
    st.stop()
if not demo and Path(folder).resolve() == Path("tests/fixtures").resolve():
    st.error("The bundled AES fixture is for offline smoke tests. Select a reviewed local corpus before enabling live model calls.")
    st.stop()

try:
    if page == "Knowledge base":
        chunks = create_chunks(load_documents(folder))
        st.subheader("Knowledge base")
        st.write(f"{len(chunks)} indexed chunks")
        st.dataframe(chunks, width="stretch")
        if st.button("Reload corpus"):
            st.cache_resource.clear()
            st.rerun()

    elif page == "Fact checker":
        st.subheader("Fact checker")
        question = st.text_input("Question", "What is AES?")
        strategy = st.selectbox("Strategy", STRATEGIES)
        custom = st.text_area(
            "Optional answer to verify (one claim per line)",
            placeholder="AES uses a 128-bit block size.",
        )

        if st.button("Verify", type="primary"):
            result = engine(demo, folder).run(question, strategy, custom or None)
            st.markdown("### Answer")
            st.write(result["answer"])
            st.write("Overall verification:", result["verification"]["status"])
            st.json(result["verification"]["summary"])

            m = result["metrics"]
            cols = st.columns(3)
            cols[0].metric("Faithfulness", f"{m['faithfulness']:.1f}%" if m["faithfulness"] is not None else "N/A")
            cols[1].metric("Hallucination", f"{m['hallucination']:.1f}%" if m["hallucination"] is not None else "N/A")
            cols[2].metric("Claim count", m["claim_count"])

            if not result["claims"]:
                st.warning("No factual claims were extracted.")
            for claim in result["claims"]:
                with st.expander(f"{claim['label']}: {claim['claim']}"):
                    st.write("Citation valid:", claim["citation_valid"])
                    st.write("Conflicting evidence:", claim["conflict"])
                    st.dataframe(claim["evidence"], width="stretch")
            with st.expander("Retrieved evidence and provenance"):
                st.write("Evidence retrieved for this question; only RAG strategies receive it during generation.")
                st.dataframe(result["retrieved_evidence"], width="stretch")
                st.write("Evidence supplied to generation")
                st.dataframe(result["generation_evidence"], width="stretch")
            st.json(m)

    elif page == "Prompt comparison":
        st.subheader("Prompt comparison")
        question = st.text_input("Question", "What is AES?")
        compare_label = "Compare six strategies"

        if st.button(compare_label, type="primary"):
            if demo:
                results = [engine(True, folder).run(question, strategy) for strategy in STRATEGIES]
            else:
                results = [engine(False, folder).run(question, strategy) for strategy in STRATEGIES]

            df = pd.DataFrame([
                {
                    "strategy": result["strategy"],
                    **result["metrics"],
                    "answer_preview": str(result["answer"]).replace("\n", " ")[:160],
                }
                for result in results
            ])
            st.dataframe(df, width="stretch")
            chart_df = df.set_index("strategy")[["faithfulness", "hallucination"]]
            st.bar_chart(chart_df)
            with st.expander("Full results"):
                st.json(results)

    else:
        st.subheader("Evaluation analytics")

        if st.button("Evaluate verifier"):
            labels_path = Path("data/ground_truth.json")
            if not labels_path.is_file():
                st.warning("No verifier evaluation labels are present. Add human-reviewed labels before calculating research metrics.")
            else:
                st.warning("These starter labels are fixtures, not a research evaluation set.")
                ground_truth = json.loads(labels_path.read_text(encoding="utf-8"))
                st.json(engine(demo, folder).benchmark_verifier(ground_truth))

        if st.button("Run starter benchmark", type="primary"):
            questions_path = Path("data/questions.json")
            if not questions_path.is_file():
                st.warning("No starter evaluation questions are present. Use the Stage 06 readiness-gated runner with approved, held-out data.")
                st.stop()
            questions = json.loads(questions_path.read_text(encoding="utf-8"))
            if demo:
                rows = []
                details = []
                app_engine = engine(True, folder)
                for question in questions:
                    for strategy in STRATEGIES:
                        result = app_engine.run(
                            question["question"],
                            strategy,
                            references=question["reference_claims"],
                        )
                        details.append(result)
                        rows.append({
                            "id": question["id"],
                            "strategy": strategy,
                            "repeat": 0,
                            "answerable": question["answerable"],
                            **result["metrics"],
                        })
                df = pd.DataFrame(rows)
                st.session_state["results"] = df
                st.session_state["details"] = details
            else:
                df, details = run_benchmark(engine(False, folder), questions)
                st.session_state["results"] = df
                st.session_state["details"] = details

        df = st.session_state.get("results")
        if df is None:
            saved = Path("results/evaluation_results.csv")
            if saved.exists():
                df = pd.read_csv(saved)

        if df is not None:
            st.dataframe(df, width="stretch")
            if "strategy" in df.columns:
                st.bar_chart(df.groupby("strategy")[["faithfulness", "hallucination"]].mean())
            st.download_button(
                "Download CSV",
                df.to_csv(index=False).encode("utf-8"),
                "evaluation_results.csv",
                "text/csv",
            )
except Exception as exc:
    st.error(f"The dashboard encountered an error: {exc}")
