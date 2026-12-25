import streamlit as st
st.title("AI-Powered Business Document & Enterprise Workflow Automation")
st.write("Welcome to our AI-powered platform that streamlines business document management and automates enterprise workflows. Our solution leverages advanced AI technologies to enhance productivity, reduce manual effort, and improve overall efficiency in your organization.")
workspace_name = st.chat_input("Enter Workspace name")
files=st.file_uploader("Upload your business documents", accept_multiple_files=True)
