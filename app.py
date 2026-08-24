import streamlit as st
import pandas as pd
import plotly.express as px
import os
import re


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="TSEC Academic Analytics",
    page_icon="🎓",
    layout="wide"
)


# ============================================================
# DATA FOLDER
# ============================================================

DATA_FOLDER = "data"

if not os.path.exists(DATA_FOLDER):
    os.makedirs(DATA_FOLDER)


# ============================================================
# SESSION STATE
# ============================================================

if "page" not in st.session_state:
    st.session_state.page = "Home"


# ============================================================
# SAVE UPLOADED FILE
# IMPORTANT: DEFINED BEFORE files_page()
# ============================================================

def save_uploaded_file(uploaded_file, filename):

    file_path = os.path.join(
        DATA_FOLDER,
        filename
    )

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return file_path


# ============================================================
# FIND DATA FILE
# ============================================================

def find_data_file(base_name):

    xlsx_file = os.path.join(
        DATA_FOLDER,
        base_name + ".xlsx"
    )

    csv_file = os.path.join(
        DATA_FOLDER,
        base_name + ".csv"
    )

    if os.path.exists(xlsx_file):
        return xlsx_file

    if os.path.exists(csv_file):
        return csv_file

    return None


# ============================================================
# READ FILE
# ============================================================

def read_data_file(file_path):

    if file_path is None:
        return None

    try:

        if file_path.lower().endswith(".csv"):

            return pd.read_csv(file_path)

        else:

            return pd.read_excel(
                file_path,
                sheet_name="Table 1",
                header=1
            )

    except Exception:

        # Fallback for Excel files where the header
        # is already in the first row
        try:

            if file_path.lower().endswith(".xlsx"):

                return pd.read_excel(
                    file_path,
                    header=0
                )

        except Exception as e:

            st.error(
                f"Unable to read file: {e}"
            )

    return None


# ============================================================
# EXTRACT SUBJECT PERFORMANCE
# ============================================================

def extract_subject_score(text, subject):

    if pd.isna(text):
        return 0

    text = str(text)

    pattern = (
        subject
        + r"\s*:\s*(\d+(?:\.\d+)?)\s*%"
    )

    match = re.search(
        pattern,
        text,
        re.IGNORECASE
    )

    if match:
        return float(match.group(1))

    return 0


# ============================================================
# LOAD COMBINED DATA
# ============================================================

def load_data():

    file_path = find_data_file(
        "combined_data"
    )

    # --------------------------------------------------------
    # FALLBACK TO ORIGINAL FILE
    # --------------------------------------------------------

    if file_path is None:

        original_file = (
            "student_dropout_data_30_students_final(1).xlsx"
        )

        if os.path.exists(original_file):
            file_path = original_file

    if file_path is None:

        old_file = (
            "student_dropout_data_30_students.xlsx"
        )

        if os.path.exists(old_file):
            file_path = old_file

    if file_path is None:
        return pd.DataFrame()

    try:

        df = read_data_file(file_path)

        if df is None:
            return pd.DataFrame()

        df = df.dropna(how="all")

        # ====================================================
        # NEW FILE FORMAT
        # ====================================================

        if "Subject-wise Academic Performance" in df.columns:

            required_columns = [
                "Student ID",
                "Student Name",
                "Attendance %",
                "Test Marks %",
                "Subject-wise Academic Performance",
                "Fee Status",
                "Risk Level"
            ]

            missing_columns = [
                col
                for col in required_columns
                if col not in df.columns
            ]

            if missing_columns:

                st.error(
                    "Missing columns in combined file: "
                    + ", ".join(missing_columns)
                )

                return pd.DataFrame()

            # Only 30 students
            df = df.head(30).copy()

            # ------------------------------------------------
            # RENAME BASIC COLUMNS
            # ------------------------------------------------

            df = df.rename(
                columns={
                    "Attendance %": "Attendance",
                    "Test Marks %": "Test Marks"
                }
            )

            # ------------------------------------------------
            # NUMERIC VALUES
            # ------------------------------------------------

            df["Attendance"] = pd.to_numeric(
                df["Attendance"],
                errors="coerce"
            ).fillna(0)

            df["Test Marks"] = pd.to_numeric(
                df["Test Marks"],
                errors="coerce"
            ).fillna(0)

            # ------------------------------------------------
            # SUBJECT-WISE PERFORMANCE
            # ------------------------------------------------

            df["Maths"] = df[
                "Subject-wise Academic Performance"
            ].apply(
                lambda x: extract_subject_score(
                    x,
                    "Maths"
                )
            )

            df["Physics"] = df[
                "Subject-wise Academic Performance"
            ].apply(
                lambda x: extract_subject_score(
                    x,
                    "Physics"
                )
            )

            df["Programming"] = df[
                "Subject-wise Academic Performance"
            ].apply(
                lambda x: extract_subject_score(
                    x,
                    "Programming"
                )
            )

            df["Electronics"] = df[
                "Subject-wise Academic Performance"
            ].apply(
                lambda x: extract_subject_score(
                    x,
                    "Electronics"
                )
            )

            # ------------------------------------------------
            # STRING COLUMNS
            # ------------------------------------------------

            df["Student ID"] = (
                df["Student ID"]
                .astype(str)
            )

            df["Student Name"] = (
                df["Student Name"]
                .astype(str)
            )

            df["Fee Status"] = (
                df["Fee Status"]
                .astype(str)
            )

            df["Risk Level"] = (
                df["Risk Level"]
                .astype(str)
            )

            return df

        # ====================================================
        # OLD FILE FORMAT SUPPORT
        # ====================================================

        elif len(df.columns) >= 10:

            df = df.iloc[:, :10]

            df.columns = [
                "Student ID",
                "Student Name",
                "Attendance",
                "Test Marks",
                "Maths",
                "Physics",
                "Programming",
                "Electronics",
                "Fee Status",
                "Risk Level"
            ]

            df = df.head(30).copy()

            numeric_columns = [
                "Attendance",
                "Test Marks",
                "Maths",
                "Physics",
                "Programming",
                "Electronics"
            ]

            for column in numeric_columns:

                df[column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                ).fillna(0)

            df["Student ID"] = (
                df["Student ID"].astype(str)
            )

            df["Student Name"] = (
                df["Student Name"].astype(str)
            )

            df["Fee Status"] = (
                df["Fee Status"].astype(str)
            )

            df["Risk Level"] = (
                df["Risk Level"].astype(str)
            )

            return df

        else:

            st.error(
                "The combined Excel file format is not correct."
            )

            return pd.DataFrame()

    except Exception as e:

        st.error(
            f"Unable to load combined data: {e}"
        )

        return pd.DataFrame()


# ============================================================
# NAVIGATION
# ============================================================

def navigation():

    st.sidebar.title(
        "🎓 TSEC Analytics"
    )

    st.sidebar.markdown(
        "### Navigation"
    )

    if st.sidebar.button(
        "🏠 Home",
        use_container_width=True
    ):

        st.session_state.page = "Home"

    if st.sidebar.button(
        "📊 Graphs",
        use_container_width=True
    ):

        st.session_state.page = "Graphs"

    if st.sidebar.button(
        "👨‍🎓 Student Analysis",
        use_container_width=True
    ):

        st.session_state.page = "Student Analysis"

    if st.sidebar.button(
        "📁 Files",
        use_container_width=True
    ):

        st.session_state.page = "Files"

    st.sidebar.divider()

    st.sidebar.caption(
        "AI-Based Student Dropout Prediction"
    )


# ============================================================
# HOME PAGE
# ============================================================

def home_page():

    st.title(
        "🎓 TSEC Academic Analytics"
    )

    st.markdown(
        """
        ## AI-Based Student Dropout Prediction & Risk Monitoring System

        This system analyzes student academic and administrative
        information to identify students who may require additional
        attention.

        ### The system monitors:

        📚 **Attendance**

        📝 **Test Marks**

        📖 **Subject-wise Academic Performance**

        💰 **Fee Status**

        ⚠️ **Dropout Risk Level**
        """
    )

    st.divider()

    df = load_data()

    if df.empty:

        st.warning(
            "No combined data file found. "
            "Please go to the Files page and upload your "
            "combined student data file."
        )

        return

    # --------------------------------------------------------
    # RISK COUNTS
    # --------------------------------------------------------

    high_risk = len(
        df[
            df["Risk Level"]
            .str.strip()
            .str.lower()
            == "high"
        ]
    )

    medium_risk = len(
        df[
            df["Risk Level"]
            .str.strip()
            .str.lower()
            == "medium"
        ]
    )

    low_risk = len(
        df[
            df["Risk Level"]
            .str.strip()
            .str.lower()
            == "low"
        ]
    )

    total_students = len(df)

    # --------------------------------------------------------
    # SUMMARY
    # --------------------------------------------------------

    st.subheader(
        "📊 Overall Student Summary"
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "👨‍🎓 Total Students",
            total_students
        )

    with col2:

        st.metric(
            "🔴 High Risk",
            high_risk
        )

    with col3:

        st.metric(
            "🟠 Medium Risk",
            medium_risk
        )

    with col4:

        st.metric(
            "🟢 Low Risk",
            low_risk
        )

    st.divider()

    st.info(
        "Use the navigation menu to open Graphs, "
        "Student Analysis or Files."
    )


# ============================================================
# GRAPHS PAGE
# ============================================================

def graphs_page():

    st.title(
        "📊 Academic Analytics & Graphs"
    )

    df = load_data()

    if df.empty:

        st.warning(
            "No data available. "
            "Please upload the combined data file "
            "from the Files page."
        )

        return

    # ========================================================
    # GRAPH 1 - RISK DISTRIBUTION
    # ========================================================

    st.subheader(
        "📈 Student Risk Distribution"
    )

    high_risk = len(
        df[
            df["Risk Level"]
            .str.strip()
            .str.lower()
            == "high"
        ]
    )

    medium_risk = len(
        df[
            df["Risk Level"]
            .str.strip()
            .str.lower()
            == "medium"
        ]
    )

    low_risk = len(
        df[
            df["Risk Level"]
            .str.strip()
            .str.lower()
            == "low"
        ]
    )

    risk_data = pd.DataFrame(
        {
            "Risk Level": [
                "High Risk",
                "Medium Risk",
                "Low Risk"
            ],
            "Students": [
                high_risk,
                medium_risk,
                low_risk
            ]
        }
    )

    risk_fig = px.bar(
        risk_data,
        x="Risk Level",
        y="Students",
        text="Students",
        title="Number of Students by Risk Level",
        color_discrete_sequence=[
            "#FF8C00"
        ]
    )

    risk_fig.update_traces(
        textposition="outside"
    )

    st.plotly_chart(
        risk_fig,
        use_container_width=True
    )

    # ========================================================
    # GRAPH 2 - RISK PERCENTAGE
    # ========================================================

    st.subheader(
        "🥧 Risk Percentage"
    )

    pie_fig = px.pie(
        risk_data,
        names="Risk Level",
        values="Students",
        hole=0.45,
        title="Student Risk Percentage",
        color_discrete_sequence=[
            "#FF0000",
            "#FF8C00",
            "#90EE90"
        ]
    )

    pie_fig.update_traces(
        textposition="inside",
        textinfo="percent+label"
    )

    st.plotly_chart(
        pie_fig,
        use_container_width=True
    )

    # ========================================================
    # GRAPH 3 - ATTENDANCE VS TEST MARKS
    # ========================================================

    st.subheader(
        "📚 Average Attendance vs Test Marks"
    )

    academic_data = pd.DataFrame(
        {
            "Metric": [
                "Average Attendance",
                "Average Test Marks"
            ],
            "Percentage": [
                df["Attendance"].mean(),
                df["Test Marks"].mean()
            ]
        }
    )

    academic_fig = px.bar(
        academic_data,
        x="Metric",
        y="Percentage",
        text="Percentage",
        title="Average Academic Indicators",
        color_discrete_sequence=[
            "#FF8C00"
        ]
    )

    academic_fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )

    academic_fig.update_yaxes(
        range=[0, 100]
    )

    st.plotly_chart(
        academic_fig,
        use_container_width=True
    )

    # ========================================================
    # GRAPH 4 - SUBJECT-WISE PERFORMANCE
    # ========================================================

    st.divider()

    st.subheader(
        "📖 Subject-wise Academic Performance"
    )

    subject_average = pd.DataFrame(
        {
            "Subject": [
                "Maths",
                "Physics",
                "Programming",
                "Electronics"
            ],
            "Average Performance": [
                df["Maths"].mean(),
                df["Physics"].mean(),
                df["Programming"].mean(),
                df["Electronics"].mean()
            ]
        }
    )

    subject_fig = px.bar(
        subject_average,
        x="Subject",
        y="Average Performance",
        text="Average Performance",
        title="Average Subject-wise Academic Performance",
        color_discrete_sequence=[
            "#FF8C00"
        ]
    )

    subject_fig.update_traces(
        texttemplate="%{text:.1f}%",
        textposition="outside"
    )

    subject_fig.update_yaxes(
        range=[0, 100],
        title="Performance (%)"
    )

    subject_fig.update_xaxes(
        title="Subject"
    )

    st.plotly_chart(
        subject_fig,
        use_container_width=True
    )


# ============================================================
# STUDENT ANALYSIS PAGE
# ============================================================

def student_analysis_page():

    st.title(
        "👨‍🎓 Individual Student Analysis"
    )

    df = load_data()

    if df.empty:

        st.warning(
            "No student data available. "
            "Please upload the combined data file."
        )

        return

    # ========================================================
    # FILTERS
    # ========================================================

    col1, col2, col3 = st.columns(3)

    with col1:

        search = st.text_input(
            "🔍 Search Student",
            placeholder="Search by name or Student ID..."
        )

    with col2:

        risk_filter = st.selectbox(
            "⚠️ Risk Level",
            [
                "All",
                "High",
                "Medium",
                "Low"
            ]
        )

    with col3:

        fee_filter = st.selectbox(
            "💰 Fee Status",
            [
                "All",
                "Paid",
                "Pending"
            ]
        )

    filtered_df = df.copy()

    # ========================================================
    # SEARCH
    # ========================================================

    if search:

        search_text = (
            search.strip().lower()
        )

        filtered_df = filtered_df[
            filtered_df["Student Name"]
            .str.lower()
            .str.contains(
                search_text,
                na=False
            )
            |
            filtered_df["Student ID"]
            .str.lower()
            .str.contains(
                search_text,
                na=False
            )
        ]

    # ========================================================
    # RISK FILTER
    # ========================================================

    if risk_filter != "All":

        filtered_df = filtered_df[
            filtered_df["Risk Level"]
            .str.strip()
            .str.lower()
            ==
            risk_filter.lower()
        ]

    # ========================================================
    # FEE FILTER
    # ========================================================

    if fee_filter != "All":

        filtered_df = filtered_df[
            filtered_df["Fee Status"]
            .str.strip()
            .str.lower()
            ==
            fee_filter.lower()
        ]

    st.subheader(
        f"Students Found: {len(filtered_df)}"
    )

    # ========================================================
    # STUDENT TABLE
    # ========================================================

    display_columns = [
        "Student ID",
        "Student Name",
        "Attendance",
        "Test Marks",
        "Maths",
        "Physics",
        "Programming",
        "Electronics",
        "Fee Status",
        "Risk Level"
    ]

    st.dataframe(
        filtered_df[display_columns],
        use_container_width=True,
        hide_index=True
    )

    if filtered_df.empty:

        st.warning(
            "No students match the selected filters."
        )

        return

    # ========================================================
    # SELECT STUDENT
    # ========================================================

    student_options = (
        filtered_df["Student Name"]
        + " ("
        + filtered_df["Student ID"]
        + ")"
    ).tolist()

    selected_student = st.selectbox(
        "👤 Select a student to view complete details",
        student_options
    )

    selected_id = (
        selected_student
        .split("(")[-1]
        .replace(")", "")
    )

    student = filtered_df[
        filtered_df["Student ID"]
        == selected_id
    ].iloc[0]

    # ========================================================
    # STUDENT HEADER
    # ========================================================

    st.divider()

    st.header(
        f"👤 {student['Student Name']}"
    )

    st.write(
        f"**Student ID:** {student['Student ID']}"
    )

    # ========================================================
    # SUMMARY
    # ========================================================

    col1, col2, col3, col4 = st.columns(4)

    with col1:

        st.metric(
            "Attendance",
            f"{student['Attendance']:.0f}%"
        )

    with col2:

        st.metric(
            "Test Marks",
            f"{student['Test Marks']:.0f}%"
        )

    with col3:

        subject_average = (
            student["Maths"]
            + student["Physics"]
            + student["Programming"]
            + student["Electronics"]
        ) / 4

        st.metric(
            "Subject Average",
            f"{subject_average:.1f}%"
        )

    with col4:

        st.metric(
            "Risk Level",
            student["Risk Level"]
        )

    # ========================================================
    # ATTENDANCE / TEST GRAPH
    # ========================================================

    st.subheader(
        "📚 Academic Performance"
    )

    academic_data = pd.DataFrame(
        {
            "Metric": [
                "Attendance",
                "Test Marks"
            ],
            "Percentage": [
                student["Attendance"],
                student["Test Marks"]
            ]
        }
    )

    academic_fig = px.bar(
        academic_data,
        x="Metric",
        y="Percentage",
        text="Percentage",
        title="Attendance vs Test Marks",
        color_discrete_sequence=[
            "#FF8C00"
        ]
    )

    academic_fig.update_traces(
        texttemplate="%{text:.0f}%",
        textposition="outside"
    )

    academic_fig.update_yaxes(
        range=[0, 100]
    )

    st.plotly_chart(
        academic_fig,
        use_container_width=True
    )

    # ========================================================
    # SUBJECT-WISE PERFORMANCE
    # ========================================================

    st.subheader(
        "📖 Subject-wise Academic Performance"
    )

    subject_data = pd.DataFrame(
        {
            "Subject": [
                "Maths",
                "Physics",
                "Programming",
                "Electronics"
            ],
            "Performance": [
                student["Maths"],
                student["Physics"],
                student["Programming"],
                student["Electronics"]
            ]
        }
    )

    subject_fig = px.bar(
        subject_data,
        x="Subject",
        y="Performance",
        text="Performance",
        title=(
            f"Subject-wise Performance - "
            f"{student['Student Name']}"
        ),
        color_discrete_sequence=[
            "#FF8C00"
        ]
    )

    subject_fig.update_traces(
        texttemplate="%{text:.0f}%",
        textposition="outside"
    )

    subject_fig.update_yaxes(
        range=[0, 100],
        title="Performance (%)"
    )

    st.plotly_chart(
        subject_fig,
        use_container_width=True
    )

    # ========================================================
    # SUBJECT DETAILS
    # ========================================================

    st.subheader(
        "📋 Subject Performance Details"
    )

    detail_col1, detail_col2 = st.columns(2)

    with detail_col1:

        st.metric(
            "📐 Maths",
            f"{student['Maths']:.0f}%"
        )

        st.metric(
            "⚡ Physics",
            f"{student['Physics']:.0f}%"
        )

    with detail_col2:

        st.metric(
            "💻 Programming",
            f"{student['Programming']:.0f}%"
        )

        st.metric(
            "🔌 Electronics",
            f"{student['Electronics']:.0f}%"
        )

    # ========================================================
    # FEE STATUS
    # ========================================================

    st.subheader(
        "💰 Fee Status"
    )

    if (
        str(student["Fee Status"])
        .strip()
        .lower()
        == "pending"
    ):

        st.error(
            "⚠️ Fee payment is pending."
        )

    else:

        st.success(
            "✅ Fee payment is completed."
        )

    # ========================================================
    # RISK ANALYSIS
    # ========================================================

    st.subheader(
        "⚠️ Risk Analysis"
    )

    risk = (
        str(student["Risk Level"])
        .strip()
        .lower()
    )

    if risk == "high":

        st.error(
            "🔴 HIGH RISK STUDENT"
        )

        st.write(
            """
            This student requires immediate attention.
            Attendance, academic performance and other
            risk factors should be monitored closely.
            """
        )

    elif risk == "medium":

        st.warning(
            "🟠 MEDIUM RISK STUDENT"
        )

        st.write(
            """
            This student should be monitored regularly.
            Early intervention can help prevent the student
            from moving into the high-risk category.
            """
        )

    else:

        st.success(
            "🟢 LOW RISK STUDENT"
        )

        st.write(
            """
            This student is currently classified as low risk.
            Continue monitoring academic performance.
            """
        )

    # ========================================================
    # RISK FACTORS
    # ========================================================

    st.subheader(
        "🔎 Potential Risk Factors"
    )

    risk_factors = []

    if student["Attendance"] < 75:
        risk_factors.append(
            "Low attendance"
        )

    if student["Test Marks"] < 60:
        risk_factors.append(
            "Low test performance"
        )

    if student["Maths"] < 60:
        risk_factors.append(
            "Low Maths performance"
        )

    if student["Physics"] < 60:
        risk_factors.append(
            "Low Physics performance"
        )

    if student["Programming"] < 60:
        risk_factors.append(
            "Low Programming performance"
        )

    if student["Electronics"] < 60:
        risk_factors.append(
            "Low Electronics performance"
        )

    if (
        str(student["Fee Status"])
        .strip()
        .lower()
        == "pending"
    ):

        risk_factors.append(
            "Pending fee payment"
        )

    if len(risk_factors) > 0:

        for factor in risk_factors:

            st.write(
                f"🔸 {factor}"
            )

    else:

        st.success(
            "No major risk factors detected."
        )


# ============================================================
# FILE VIEWER
# ============================================================

def display_uploaded_file(
    file_path,
    file_title,
    download_key
):

    if file_path is None:

        st.info(
            "No file uploaded yet."
        )

        return

    filename = os.path.basename(
        file_path
    )

    # --------------------------------------------------------
    # CLICKABLE FILE VIEWER
    # --------------------------------------------------------

    with st.expander(
        f"📄 {filename}  |  Click to View",
        expanded=False
    ):

        st.markdown(
            f"### 📊 {file_title}"
        )

        try:

            data = read_data_file(
                file_path
            )

            if data is None:

                st.error(
                    "Unable to read this file."
                )

                return

            # ------------------------------------------------
            # RECORD COUNT
            # ------------------------------------------------

            st.write(
                f"**Total Records: {len(data)}**"
            )

            # ------------------------------------------------
            # SHOW ALL DATA
            # ------------------------------------------------

            st.dataframe(
                data,
                use_container_width=True,
                hide_index=True
            )

            # ------------------------------------------------
            # DOWNLOAD
            # ------------------------------------------------

            with open(
                file_path,
                "rb"
            ) as f:

                st.download_button(
                    "⬇️ Download File",
                    f,
                    file_name=filename,
                    key=download_key
                )

        except Exception as e:

            st.error(
                f"Error opening file: {e}"
            )


# ============================================================
# FILES PAGE
# ============================================================

def files_page():

    st.title(
        "📁 Student Data Files"
    )

    st.write(
        "Upload, view and manage your student data files."
    )

    st.info(
        """
        Upload the five files separately.
        Click on any uploaded filename to view its
        complete contents.
        """
    )

    st.divider()

    # ========================================================
    # 1. ATTENDANCE
    # ========================================================

    st.subheader(
        "1️⃣ Attendance Data"
    )

    attendance_file = st.file_uploader(
        "Upload Attendance File",
        type=["xlsx", "csv"],
        key="attendance_upload"
    )

    if attendance_file:

        extension = (
            attendance_file.name
            .split(".")[-1]
            .lower()
        )

        save_uploaded_file(
            attendance_file,
            f"attendance.{extension}"
        )

        st.success(
            "✅ Attendance file uploaded successfully."
        )

    attendance_path = find_data_file(
        "attendance"
    )

    display_uploaded_file(
        attendance_path,
        "Attendance Data",
        "download_attendance"
    )

    # ========================================================
    # 2. TEST MARKS
    # ========================================================

    st.subheader(
        "2️⃣ Test Marks Data"
    )

    test_file = st.file_uploader(
        "Upload Test Marks File",
        type=["xlsx", "csv"],
        key="test_upload"
    )

    if test_file:

        extension = (
            test_file.name
            .split(".")[-1]
            .lower()
        )

        save_uploaded_file(
            test_file,
            f"test_marks.{extension}"
        )

        st.success(
            "✅ Test marks file uploaded successfully."
        )

    test_path = find_data_file(
        "test_marks"
    )

    display_uploaded_file(
        test_path,
        "Test Marks Data",
        "download_test"
    )

    # ========================================================
    # 3. SUBJECT HISTORY
    # ========================================================

    st.subheader(
        "3️⃣ Subject-wise Academic Performance"
    )

    subject_file = st.file_uploader(
        "Upload Subject History File",
        type=["xlsx", "csv"],
        key="subject_upload"
    )

    if subject_file:

        extension = (
            subject_file.name
            .split(".")[-1]
            .lower()
        )

        save_uploaded_file(
            subject_file,
            f"subject_history.{extension}"
        )

        st.success(
            "✅ Subject history file uploaded successfully."
        )

    subject_path = find_data_file(
        "subject_history"
    )

    display_uploaded_file(
        subject_path,
        "Subject-wise Academic Performance",
        "download_subject"
    )

    # ========================================================
    # 4. FEE STATUS
    # ========================================================

    st.subheader(
        "4️⃣ Fee Status Data"
    )

    fee_file = st.file_uploader(
        "Upload Fee Status File",
        type=["xlsx", "csv"],
        key="fee_upload"
    )

    if fee_file:

        extension = (
            fee_file.name
            .split(".")[-1]
            .lower()
        )

        save_uploaded_file(
            fee_file,
            f"fee_status.{extension}"
        )

        st.success(
            "✅ Fee status file uploaded successfully."
        )

    fee_path = find_data_file(
        "fee_status"
    )

    display_uploaded_file(
        fee_path,
        "Fee Status Data",
        "download_fee"
    )

    # ========================================================
    # 5. COMBINED DATA
    # ========================================================

    st.divider()

    st.subheader(
        "5️⃣ Combined Student Data"
    )

    st.write(
        "This file contains all student information "
        "used by the dashboard."
    )

    combined_file = st.file_uploader(
        "Upload Combined Data File",
        type=["xlsx", "csv"],
        key="combined_upload"
    )

    if combined_file:

        extension = (
            combined_file.name
            .split(".")[-1]
            .lower()
        )

        save_uploaded_file(
            combined_file,
            f"combined_data.{extension}"
        )

        st.success(
            "✅ Combined data uploaded successfully."
        )

        st.rerun()

    combined_path = find_data_file(
        "combined_data"
    )

    display_uploaded_file(
        combined_path,
        "Combined Student Data - All 30 Students",
        "download_combined"
    )


# ============================================================
# MAIN APPLICATION
# ============================================================

navigation()


# ============================================================
# SHOW ONLY SELECTED PAGE
# ============================================================

if st.session_state.page == "Home":

    home_page()

elif st.session_state.page == "Graphs":

    graphs_page()

elif st.session_state.page == "Student Analysis":

    student_analysis_page()

elif st.session_state.page == "Files":

    files_page()