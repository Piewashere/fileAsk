from gpt4all import GPT4All
import PyPDF2
import streamlit as st
import os

# JS to close tab, doesn't work as intended
close_script = """
<script>
    window.close();
</script>
"""


# Center the title using HTML
st.markdown("<h1 style='text-align: center;'>PDF/.PY/.JAVA/.JS Ask Anything (uses file as context)</h1>", unsafe_allow_html=True)

if st.button("Shutdown"):
    st.markdown(close_script, unsafe_allow_html=True)
    st.warning("Shutting down the server...")
    os._exit(0)


model = GPT4All("Phi-3-mini-4k-instruct.Q4_0.gguf", model_type="llama")

st.write("Upload a PDF or code/text file, then ask questions about its content.")
uploaded_file = st.file_uploader("", type=["pdf", "py", "java", "js", "txt"])

if uploaded_file:
    # check that the file extension is either pdf, py, java, or js
    if uploaded_file.type == "application/pdf":
        # load text for PDF
        reader = PyPDF2.PdfReader(uploaded_file)
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text

        # store original text for follow-up Q&A
        st.session_state['original_text'] = text

    else:
        name = uploaded_file.name.lower()
        if name.endswith((".py", ".java", ".js", ".txt")):
            raw = uploaded_file.read()
            try:
                text = raw.decode("utf-8")
            except Exception:
                text = raw.decode("latin-1", errors="ignore")
            try:
                uploaded_file.seek(0)
            except Exception:
                pass

            # store original text for follow-up Q&A
            st.session_state['original_text'] = text
        else:
            st.error("Unsupported file type.")
            st.stop()

    st.session_state.setdefault('conversations', [])

    # Render conversation history (if any)
    if st.session_state.get('conversations'):
        st.markdown("#### Conversation history")
        for qi, ai in st.session_state['conversations']:
            st.write("Q: " + qi)
            st.write(ai)

    st.markdown("### Ask a question about this file")
    st.write("The model will use the uploaded file content as context to answer.")

    # Ask form: input on left, Ask button on right
    with st.form(key="ask_form"):
        col1, col2 = st.columns([0.88, 0.12])
        with col1:
            question = st.text_input("Your question:", key="ask_input")
        with col2:
            submitted = st.form_submit_button("Ask")
        if submitted:
            q = question.strip()
            if q:
                prompt = (
                    "Use the following context to answer the question concisely.\n\n"
                    f"Context:\n{st.session_state.get('original_text','')}\n\n"
                    f"Question: {q}\n\nAnswer concisely."
                )
                with st.spinner("Generating answer..."):
                    with model.chat_session():
                        answer = model.generate(prompt, max_tokens=512)
                st.session_state['conversations'].append((q, answer))

    # Re-render conversation history after submission
    if st.session_state.get('conversations'):
        st.markdown("#### Conversation history")
        for qi, ai in st.session_state['conversations']:
            st.write("Q: " + qi)
            st.write(ai)
