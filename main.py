import utils.clients
import utils.http_session
import utils.transport
import utils.session
import streamlit as st
import pandas as pd
import os
import time
from io import BytesIO

# Configure the Streamlit app
st.set_page_config(page_title="Data Cleaner", layout="wide")

st.markdown(
    """
    <style>
        body {
            background-color: #f4f6f8;
            color: #333;
            font-family: 'Arial', sans-serif;
        }
        .block-container {
            padding: 2rem 3rem;
            border-radius: 12px;
            background: #ffffff;
            box-shadow: 0px 5px 15px rgba(0, 0, 0, 0.1);
        }
        h1, h2, h3, h4, h5, h6 {
            color: #005a9c;
        }
        .stButton>button {
            background: linear-gradient(45deg, #0066cc, #004b99);
            color: white;
            transition: 0.2s ease-in-out;
            border-radius: 8px;
            box-shadow: 2px 2px 6px rgba(0,0,0,0.1);
        }
        .stButton>button:hover,
        .stButton>button:focus,
        .stButton>button:active {
        
            background: linear-gradient(45deg, #004b99, #003b80);
            box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.2);
            transform: translateY(-2px);
            color:white !important;
        }
        .stDownloadButton>button {
            background: linear-gradient(45deg, #0066cc, #004b99);
            color: white;
            transition: 0.2s ease-in-out;
            border-radius: 8px;
            box-shadow: 2px 2px 6px rgba(0,0,0,0.1);
        }
        .stDownloadButton>button:hover {
            background: linear-gradient(45deg, #004b99, #003b80);
            box-shadow: 0px 4px 10px rgba(0, 0, 0, 0.2);
            transform: translateY(-2px);
            color:white !important;
        }
        .stDataFrame, .stTable {
            border-radius: 10px;
            border: 1px solid #ddd;
            overflow: hidden;
        }
        .css-1aumxhk, .css-18e3th9 {
            text-align: left;
            color: black;
        }
        .stRadio>label {
            font-weight: bold;
            color: black;
        }
        .stCheckbox>label {
            color: black;
        }
        .stExpander {
            border-radius: 8px;
            border: 1px solid #ddd;
            background: #f9fafb;
        }
        .stExpander summary {
            font-weight: bold;
            font-size: 1.1rem;
            color: #005a9c;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Main Title & Description
st.title("🚀 Data Cleaner - CSV & Excel Converter")
st.write(
    "Easily manipulate and clean your data files with visualization and one-click conversions."
)

# File Upload Section
uploaded_files = st.file_uploader(
    "📂 Upload CSV or Excel files:", type=["csv", "xlsx"], accept_multiple_files=True
)

if uploaded_files:
    for file in uploaded_files:
        file_extension = os.path.splitext(file.name)[-1].lower()

        # Read file into DataFrame
        if file_extension == ".csv":
            df = pd.read_csv(file)
        elif file_extension == ".xlsx":
            df = pd.read_excel(file, engine="openpyxl")
        else:
            st.error(f"❌ Unsupported file type: {file_extension}")
            continue

        # File Info & Preview
        st.subheader(f"📄 {file.name} - {file.size / 1024:.2f} KB")
        st.write("🔍 **Preview of the Uploaded File:**")
        st.dataframe(df.head())

        # Data Cleaning Options
        with st.expander(f"🛠️ Data Cleaning Options ({file.name})"):
            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    f"Remove Duplicates ({file.name})",
                    key=f"remove_duplicates_{file.name}",
                ):
                    df.drop_duplicates(inplace=True)
                    st.success("✅ Duplicates Removed!")

            with col2:
                if st.button(
                    f"Fill Missing Values ({file.name})",
                    key=f"file_missing_{file.name}",
                ):
                    numeric_cols = df.select_dtypes(include=["number"]).columns
                    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
                    st.success("✅ Missing Values Filled!")

        # Column Selection for Processing
        with st.expander(f"🎯 Select Columns ({file.name})"):
            columns = st.multiselect("Choose columns:", df.columns, default=df.columns)
            df = df[columns]

        # Data Visualization
        with st.expander(f"📊 Visualize Data ({file.name})"):
            numeric_cols = df.select_dtypes(include=["number"]).columns
            if len(numeric_cols) >= 2:
                st.bar_chart(df[numeric_cols[:2]])
            else:
                st.warning("⚠️ Not enough numeric columns available for plotting.")

        # Conversion Section
        st.subheader(f"🔄 Convert {file.name}")
        conversion_type = st.radio(f"Convert to:", ["CSV", "Excel"], key=file.name)

        if st.button(f"Convert {file.name}"):
            with st.spinner("Processing..."):
                time.sleep(1.5)  # Simulate processing time

                buffer = BytesIO()

                if conversion_type == "CSV":
                    file_name = file.name.replace(file_extension, ".csv")
                    df.to_csv(buffer, index=False)
                    mime_type = "text/csv"
                elif conversion_type == "Excel":
                    file_name = file.name.replace(file_extension, ".xlsx")
                    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
                        df.to_excel(writer, index=False, sheet_name="Sheet1")
                    mime_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"

                buffer.seek(0)

            # Download Button
            st.download_button(
                label=f"⬇️ Download {file.name} as {conversion_type}",
                data=buffer,
                file_name=file_name,
                mime=mime_type,
            )

    st.success("🎉 All files processed successfully!")
else:
    st.warning("⚠️ Please upload at least one file to get started.")
