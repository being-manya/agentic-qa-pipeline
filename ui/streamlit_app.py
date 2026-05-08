import streamlit as st
import requests
import os

st.set_page_config(page_title="QA Agent Orchestrator", layout="wide")

st.title("🤖 Multi-Agent QA Orchestrator")
st.markdown("Enter a user story to generate scenarios, create test code, run tests, and analyze failures end-to-end.")

user_story = st.text_area("User Story", height=150, placeholder="As a user, I should be able to log in using valid credentials.")

if st.button("Run Orchestration"):
    if not user_story.strip():
        st.warning("Please enter a user story first.")
    else:
        with st.spinner("Running Agents..."):
            try:
                # Call local FastAPI endpoint
                api_url = os.environ.get("API_URL", "http://localhost:8000")
                response = requests.post(f"{api_url}/generate-tests", json={"user_story": user_story})

                if response.status_code == 200:
                    data = response.json()

                    st.success("Orchestration Complete!")

                    col1, col2 = st.columns(2)

                    with col1:
                        st.subheader("1. Generated Scenarios")
                        st.json(data.get("scenarios", []))

                        st.subheader("3. Execution Logs")
                        st.code(data.get("execution_summary", "No logs"), language="bash")

                    with col2:
                        st.subheader("2. Generated PyTest Code")
                        files = data.get("generated_files", {})
                        if files:
                            for filename, code in files.items():
                                st.markdown(f"**{filename}**")
                                st.code(code, language="python")
                        else:
                            st.write("No files generated.")

                        st.subheader("4. Failure Analysis")
                        st.markdown(data.get("failure_analysis", "No analysis available."))

                else:
                    st.error(f"Error: {response.text}")

            except Exception as e:
                st.error(f"Failed to connect to API: {e}")
