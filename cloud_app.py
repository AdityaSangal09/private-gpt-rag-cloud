import streamlit as st
import boto3
import os
import time

BUCKET_NAME = os.getenv("BUCKET_NAME")
#BUCKET_NAME = "private-gpt-ad"
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

st.set_page_config(page_title="PrivateGPT Cloud", layout="wide")
st.title("PrivateGPT: AWS Cloud Deployment")

try:
    s3_client = boto3.client('s3', region_name=AWS_REGION)
    st.sidebar.success(f"IAM Auth Success: {BUCKET_NAME}")
except Exception as e:
    st.sidebar.error(f"Connection Failed: {e}")

with st.sidebar:
    st.header("Upload to S3")
    uploaded_file = st.file_uploader("Choose PDF", type="pdf")
    if uploaded_file and st.button("Upload"):
        with st.spinner("Uploading..."):
            s3_client.upload_fileobj(uploaded_file, BUCKET_NAME, uploaded_file.name)
            st.success("Uploaded to Cloud Storage")
            st.session_state['processed'] = True

if prompt := st.chat_input("Ask a question..."):
    with st.chat_message("user"):
        st.write(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Mock AI Thinking..."):
            time.sleep(1)
            st.write(f"**[Cloud Mock Response]**\nI found your file in **S3 Bucket: {BUCKET_NAME}**.\nRunning on **EC2 (t2.micro)**. RAG Pipeline simulated.")