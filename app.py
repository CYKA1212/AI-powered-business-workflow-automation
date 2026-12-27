import streamlit as st
from pdfread import read_pdf
from aientry import docclassifier
from clause import clausefinder
st.title("AI-Powered Business Document & Enterprise Workflow Automation")
st.write("Welcome to our AI-powered platform that streamlines business document management and automates enterprise workflows. Our solution leverages advanced AI technologies to enhance productivity, reduce manual effort, and improve overall efficiency in your organization.")
workspace_name = st.chat_input("Enter Workspace name")
files=st.file_uploader("Upload your business documents", accept_multiple_files=True)
if st.button("Process Documents"):
    documents = read_pdf(files)
    st.progress(100)
    st.success("Documents processed successfully!")
    st.write("Here are the details of the processed documents:")
    for doc in documents:
        st.write(f"File Name: {doc['file_name']}")
        st.write(f"Classification: {doc['classification'].file_reference}, Type: {doc['classification'].type}, Parties: {doc['classification'].parties}, Effective Date: {doc['classification'].effective_date}, Version: {doc['classification'].version}")
        st.write(f"Reason for classification: {doc['classification'].reason}")
        for clause in doc['clauses'].clauses:
            st.write(f"Clause ID: {clause.cl_id}, Clause Type: {clause.clause_type}, Text: {clause.text}, Source Span: {clause.source_span}")
            