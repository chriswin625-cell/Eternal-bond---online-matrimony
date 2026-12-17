import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Preformatted, Image
)
from reportlab.pdfgen import canvas

class NumberedCanvas(canvas.Canvas):
    """
    Two-pass canvas to dynamically compute and print total page count
    along with running header and running footer on each page.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#4A5568"))

        # Header (Pages 2+)
        if self._pageNumber > 1:
            self.drawString(38, 810, "Eternal Bond — ADBMS Project Phases Documentation (Phases 1 to 4)")
            self.drawRightString(557, 810, "MCA Semester 1 | ADBMS Lab")
            self.setStrokeColor(colors.HexColor("#CBD5E0"))
            self.setLineWidth(0.6)
            self.line(38, 804, 557, 804)

        # Footer (All pages)
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.6)
        self.line(38, 42, 557, 42)

        self.setFont("Helvetica", 8)
        self.drawString(38, 30, "Kristu Jayanti Deemed to be University  •  Autonomous  •  Bengaluru")
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(557, 30, page_text)
        self.restoreState()


def build_phases_pdf(filename="Eternal_Bond_ADBMS_Phases_Report.pdf"):
    pdf_path = os.path.join(os.getcwd(), filename)
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        leftMargin=38,
        rightMargin=38,
        topMargin=46,
        bottomMargin=48
    )

    styles = getSampleStyleSheet()

    # Brand Colors
    primary_color = colors.HexColor("#1A365D")   # Deep Slate Navy
    burgundy = colors.HexColor("#800020")        # Classic Academic Burgundy
    accent_blue = colors.HexColor("#2B6CB0")     # Medium Royal Blue
    charcoal = colors.HexColor("#2D3748")        # Body charcoal
    light_bg = colors.HexColor("#F8FAFC")        # Soft grey background
    code_bg = colors.HexColor("#F1F5F9")         # Slate code background
    border_color = colors.HexColor("#CBD5E0")

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=burgundy,
        alignment=1, # Center
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#4A5568"),
        alignment=1,
        spaceAfter=10
    )

    phase_header_style = ParagraphStyle(
        'PhaseH1',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=primary_color,
        spaceBefore=12,
        spaceAfter=6,
        keepWithNext=True
    )

    subhead_style = ParagraphStyle(
        'PhaseH2',
        parent=styles['Heading3'],
        fontName='Helvetica-Bold',
        fontSize=9.5,
        leading=13,
        textColor=accent_blue,
        spaceBefore=7,
        spaceAfter=3,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'CustomBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8.6,
        leading=12,
        textColor=charcoal,
        spaceAfter=5
    )

    sql_code_style = ParagraphStyle(
        'SQLCodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=6.8,
        leading=9.0,
        textColor=colors.HexColor("#0F172A")
    )

    code_block = sql_code_style

    table_cell = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.6,
        leading=10.0,
        textColor=charcoal
    )

    table_cell_bold = ParagraphStyle(
        'TableCellBold',
        parent=table_cell,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor("#1A202C")
    )

    table_header = ParagraphStyle(
        'TableHead',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=7.8,
        leading=10.2,
        textColor=colors.white,
        alignment=0
    )

    def make_box(text, style=sql_code_style, bg=code_bg, border=border_color, width=519):
        p = Preformatted(text.strip(), style)
        t = Table([[p]], colWidths=[width])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), bg),
            ('BOX', (0,0), (-1,-1), 0.8, border),
            ('TOPPADDING', (0,0), (-1,-1), 4),
            ('BOTTOMPADDING', (0,0), (-1,-1), 4),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('RIGHTPADDING', (0,0), (-1,-1), 6),
        ]))
        return t

    story = []

    # =========================================================================
    # HEADER & TITLE BLOCK
    # =========================================================================
    if os.path.exists("image1.jpeg"):
        try:
            logo_img = Image("image1.jpeg", width=420, height=98)
            logo_img.hAlign = 'CENTER'
            story.append(logo_img)
            story.append(Spacer(1, 4))
        except Exception:
            pass

    story.append(Paragraph("DEPARTMENT OF COMPUTER SCIENCE (MCA)  •  ADBMS PRACTICAL CASE STUDY", ParagraphStyle('SubUniHead', fontName='Helvetica-Bold', fontSize=9, leading=12, textColor=burgundy, alignment=1)))
    story.append(Paragraph("Course: Advanced Database Management Systems (ADBMS)  |  Academic Year: 2026", ParagraphStyle('CourseSub', fontName='Helvetica', fontSize=8, leading=10, textColor=colors.HexColor("#4A5568"), alignment=1)))
    story.append(Spacer(1, 4))
    story.append(HRFlowable(width="100%", thickness=1.5, color=burgundy, spaceAfter=8, spaceBefore=2))

    story.append(Paragraph("ADVANCED DATABASE MANAGEMENT SYSTEMS: FOUR PHASES EXECUTION REPORT", title_style))
    story.append(Paragraph("Project Case Study: Eternal Bond — Advanced Matrimonial Matchmaking & Database System", subtitle_style))

    # Banner summarizing the 4 Phases
    banner_data = [
        [
            Paragraph("<b>COMPREHENSIVE 4-PHASE ADBMS PROJECT EXECUTION BREAKDOWN:</b><br/>"
                      "<b>PHASE 1: Data Modelling and Dataset Design</b> (Entities, ER Model, Relational Schema, 3NF Normalization)<br/>"
                      "<b>PHASE 2: Database Creation and Data Preparation</b> (DDL Tables, DML Seed Data, NULL Handling, Basic Queries, Aggregates)<br/>"
                      "<b>PHASE 3: Data Querying and Analytical Operations</b> (Joins, Nested & Subqueries, Views, EXPLAIN Execution, Stored Procedures)<br/>"
                      "<b>PHASE 4: Data Integrity and Transaction Handling</b> (TCL COMMIT/ROLLBACK/SAVEPOINT, Atomicity Scenarios, Concurrency, Constraints)", 
                      ParagraphStyle('BannerText', fontName='Helvetica', fontSize=8, leading=11.5, textColor=primary_color, alignment=1))
        ]
    ]
    t_banner = Table(banner_data, colWidths=[519])
    t_banner.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#EBF8FF")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#3182CE")),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_banner)
    story.append(Spacer(1, 8))

    # =========================================================================
    # PHASE 1: DATA MODELLING AND DATASET DESIGN
    # =========================================================================
    story.append(Paragraph("PHASE 1: DATA MODELLING AND DATASET DESIGN", phase_header_style))
    story.append(HRFlowable(width="100%", thickness=1, color=burgundy, spaceAfter=6, spaceBefore=1))

    p1_desc = (
        "<b>1.1 Real-World Dataset Identification:</b><br/>"
        "The project models a real-world enterprise online matrimonial system, <i>Eternal Bond</i>. The dataset captures sensitive multi-dimensional profiles, including user authentication credentials, biographical attributes, cultural affiliations (religion, mother tongue), educational/career attainments, annual financial compensation, lifestyle habits, multi-photo visual representations, partner preference filters, bidirectional match requests, direct messages, and privacy isolation blocks.<br/>"
        "The test dataset is populated with <b>33 comprehensive Indian demographic records</b> (16 males, 16 females, 1 super administrator), featuring realistic regional representation: <b>9 Christian profiles</b> and <b>12 Kerala Malayali profiles</b> across Kochi, Kottayam, Kozhikode, Trivandrum, and Palakkad, alongside pan-Indian profiles from Mumbai, Bangalore, Delhi, Pune, Kolkata, and Hyderabad."
    )
    story.append(Paragraph(p1_desc, body_style))
    story.append(Spacer(1, 4))

    p1_entities = (
        "<b>1.2 Entity & Attribute Extraction:</b><br/>"
        "From the domain requirements, six core relational entities and their business attributes were extracted:<br/>"
        "1. <b>USERS (Authentication & Security):</b> <code>id</code> (PK), <code>email</code> (UQ), <code>password_hash</code>, <code>role</code>, <code>status</code> ('Active'/'Frozen'), <code>security_question</code>, <code>security_answer_hash</code>, <code>reset_token</code>, <code>reset_token_expiry</code>, <code>created_at</code>.<br/>"
        "2. <b>PROFILES (Biographical & Career):</b> <code>id</code> (PK), <code>user_id</code> (FK), <code>full_name</code>, <code>gender</code>, <code>dob</code>, <code>marital_status</code>, <code>religion</code>, <code>mother_tongue</code>, <code>education</code>, <code>profession</code>, <code>income</code>, <code>city</code>, <code>country</code>, <code>height</code>, <code>lifestyle_veg</code>, <code>lifestyle_drink</code>, <code>lifestyle_smoke</code>, <code>bio</code>, <code>avatar_color</code>, <code>avatar_text</code>, <code>profile_pic</code>, <code>photo1</code>..<code>photo5</code>.<br/>"
        "3. <b>PARTNER_PREFERENCES (Partner Criteria):</b> <code>id</code> (PK), <code>user_id</code> (FK, UQ), <code>min_age</code>, <code>max_age</code>, <code>religion</code>, <code>mother_tongue</code>, <code>min_income</code>, <code>city</code>.<br/>"
        "4. <b>INTERESTS (Connection State Machine):</b> <code>id</code> (PK), <code>sender_id</code> (FK), <code>receiver_id</code> (FK), <code>status</code> ('pending'/'accepted'/'declined'), <code>sent_at</code>, <code>updated_at</code>.<br/>"
        "5. <b>MESSAGES (Direct Communication):</b> <code>id</code> (PK), <code>sender_id</code> (FK), <code>receiver_id</code> (FK), <code>message_text</code>, <code>sent_at</code>, <code>read_status</code>.<br/>"
        "6. <b>BLOCKED_USERS (Privacy Barrier):</b> <code>id</code> (PK), <code>blocker_id</code> (FK), <code>blocked_id</code> (FK), <code>reason</code>, <code>created_at</code>."
    )
    story.append(Paragraph(p1_entities, body_style))
    story.append(Spacer(1, 4))

    p1_er_text = (
        "<b>1.3 Entity-Relationship (ER) Model with Relationships & Cardinalities:</b><br/>"
        "• <code>USERS</code> &harr; <code>PROFILES</code>: <b>1 : 1 Relationship</b> (Each registered user owns exactly one profile; mandatory participation).<br/>"
        "• <code>USERS</code> &harr; <code>PARTNER_PREFERENCES</code>: <b>1 : 1 Relationship</b> (Each user defines one set of expectations; enforced via UNIQUE FK).<br/>"
        "• <code>USERS</code> &harr; <code>INTERESTS</code>: <b>1 : M (Recursive M : N)</b> (A user can dispatch multiple interests and receive multiple interests).<br/>"
        "• <code>USERS</code> &harr; <code>MESSAGES</code>: <b>1 : M (Recursive M : N)</b> (A user can author multiple messages and receive multiple messages).<br/>"
        "• <code>USERS</code> &harr; <code>BLOCKED_USERS</code>: <b>1 : M (Recursive M : N)</b> (A user can initiate multiple blocks and be blocked by multiple users)."
    )
    story.append(Paragraph(p1_er_text, body_style))
    story.append(Spacer(1, 3))

    er_diag_ascii = (
        "+-----------------------------------------------------------------------------------------+\n"
        "|                             ENTITY-RELATIONSHIP (ER) DIAGRAM                            |\n"
        "+-----------------------------------------------------------------------------------------+\n"
        "   +------------------------+                    +--------------------------------+\n"
        "   |         USERS          | 1                1 |            PROFILES            |\n"
        "   +------------------------+--------------------+--------------------------------+\n"
        "   | PK  id                 |                    | PK  id                         |\n"
        "   |     email (UQ)         |                    | FK  user_id (1:1 with users)   |\n"
        "   |     password_hash      |                    |     full_name, gender, dob     |\n"
        "   |     role, status       |                    |     religion, mother_tongue    |\n"
        "   |     security_q & hash  |                    |     profession, income, city   |\n"
        "   |     reset_token & exp  |                    |     photo1..photo5             |\n"
        "   +------------------------+                    +--------------------------------+\n"
        "        | 1            | 1                       +--------------------------------+\n"
        "        |              +-------------------------|      PARTNER_PREFERENCES       |\n"
        "        | 1                                    1 +--------------------------------+\n"
        "        |                                        | PK  id, FK user_id (UQ)       |\n"
        "        |                                        | min_age, max_age, min_income   |\n"
        "        | M            | M                       +--------------------------------+\n"
        "   +----+-------+ +----+-------+ +-----------------------+\n"
        "   | INTERESTS  | |  MESSAGES  | |     BLOCKED_USERS     |\n"
        "   +------------+ +------------+ +-----------------------+\n"
        "   | PK id      | | PK id      | | PK id                 |\n"
        "   | FK sender  | | FK sender  | | FK blocker_id (users) |\n"
        "   | FK receiver| | FK receiver| | FK blocked_id (users) |\n"
        "   | status     | | message    | | UQ (blocker, blocked) |\n"
        "   +------------+ +------------+ +-----------------------+\n"
        "+-----------------------------------------------------------------------------------------+"
    )
    story.append(make_box(er_diag_ascii, code_block))
    story.append(Spacer(1, 4))

    p1_norm = (
        "<b>1.4 Conversion to Relational Schema & Normalization up to 3NF:</b><br/>"
        "• <b>1NF (First Normal Form):</b> All multi-valued and composite attributes were eliminated. Multi-photo gallery slots are mapped to atomic column slots (<code>photo1</code>..<code>photo5</code>), and discrete lifestyle traits are stored in dedicated atomic columns.<br/>"
        "• <b>2NF (Second Normal Form):</b> Composite key junction tables (<code>interests</code> on <code>sender_id, receiver_id</code> and <code>blocked_users</code> on <code>blocker_id, blocked_id</code>) were established with surrogate primary keys (<code>id AUTO_INCREMENT</code>) and composite <code>UNIQUE KEY</code> constraints, eliminating partial functional dependencies on composite keys.<br/>"
        "• <b>3NF (Third Normal Form):</b> Transitive functional dependencies were eliminated ($X \\rightarrow Y \\rightarrow Z$). E.g., candidate <code>age</code> is **not** stored as a column; it is derived at query/runtime from Date of Birth (<code>dob</code>) and <code>CURRENT_DATE</code>. Storing age directly would introduce a transitive dependency on the system date and cause update anomalies."
    )
    story.append(Paragraph(p1_norm, body_style))
    story.append(Spacer(1, 8))

    # =========================================================================
    # PHASE 2: DATABASE CREATION AND DATA PREPARATION
    # =========================================================================
    story.append(Paragraph("PHASE 2: DATABASE CREATION AND DATA PREPARATION", phase_header_style))
    story.append(HRFlowable(width="100%", thickness=1, color=burgundy, spaceAfter=6, spaceBefore=1))

    story.append(Paragraph("<b>2.1 Database & Table Creation using SQL (DDL):</b>", subhead_style))
    p2_ddl_1 = (
        "CREATE DATABASE IF NOT EXISTS eternal_bond_db;\n"
        "USE eternal_bond_db;\n"
        "\n"
        "-- Drop dependent tables first for clean recreation\n"
        "DROP TABLE IF EXISTS messages, blocked_users, interests, partner_preferences, profiles, users;\n"
        "\n"
        "-- 1. Users Table (Authentication & Access Control)\n"
        "CREATE TABLE users (\n"
        "    id INT AUTO_INCREMENT PRIMARY KEY,\n"
        "    email VARCHAR(255) NOT NULL UNIQUE,\n"
        "    password_hash VARCHAR(255) NOT NULL,\n"
        "    role ENUM('user', 'admin') DEFAULT 'user',\n"
        "    status VARCHAR(50) DEFAULT 'Active',\n"
        "    security_question VARCHAR(255) DEFAULT 'What was the name of your first school?',\n"
        "    security_answer_hash VARCHAR(255) DEFAULT NULL,\n"
        "    reset_token VARCHAR(64) DEFAULT NULL,\n"
        "    reset_token_expiry DATETIME DEFAULT NULL,\n"
        "    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP\n"
        ") ENGINE=InnoDB;"
    )
    story.append(make_box(p2_ddl_1))
    story.append(Spacer(1, 4))

    p2_ddl_2 = (
        "-- 2. Profiles Table (1:1 with users, cascading foreign key)\n"
        "CREATE TABLE profiles (\n"
        "    id INT AUTO_INCREMENT PRIMARY KEY,\n"
        "    user_id INT NOT NULL,\n"
        "    full_name VARCHAR(100) NOT NULL,\n"
        "    gender ENUM('Male', 'Female', 'Other') NOT NULL,\n"
        "    dob DATE NOT NULL,\n"
        "    marital_status VARCHAR(50) DEFAULT 'Never Married',\n"
        "    religion VARCHAR(100) NOT NULL,\n"
        "    mother_tongue VARCHAR(100) NOT NULL,\n"
        "    education VARCHAR(150),\n"
        "    profession VARCHAR(150),\n"
        "    income INT DEFAULT 0,\n"
        "    city VARCHAR(100) NOT NULL,\n"
        "    country VARCHAR(100) DEFAULT 'India',\n"
        "    height DECIMAL(5,2),\n"
        "    lifestyle_veg VARCHAR(50) DEFAULT 'Vegetarian',\n"
        "    lifestyle_drink VARCHAR(50) DEFAULT 'No',\n"
        "    lifestyle_smoke VARCHAR(50) DEFAULT 'No',\n"
        "    bio TEXT,\n"
        "    avatar_color VARCHAR(20) DEFAULT '#B76E79',\n"
        "    avatar_text VARCHAR(10) DEFAULT '',\n"
        "    profile_pic VARCHAR(255) DEFAULT NULL,\n"
        "    photo1 VARCHAR(255) DEFAULT NULL,\n"
        "    photo2 VARCHAR(255) DEFAULT NULL,\n"
        "    photo3 VARCHAR(255) DEFAULT NULL,\n"
        "    photo4 VARCHAR(255) DEFAULT NULL,\n"
        "    photo5 VARCHAR(255) DEFAULT NULL,\n"
        "    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE\n"
        ") ENGINE=InnoDB;"
    )
    story.append(make_box(p2_ddl_2))
    story.append(Spacer(1, 4))

    p2_ddl_3 = (
        "-- 3. Partner Preferences Table (1:1 with users, UNIQUE constraint on user_id)\n"
        "CREATE TABLE partner_preferences (\n"
        "    id INT AUTO_INCREMENT PRIMARY KEY,\n"
        "    user_id INT NOT NULL UNIQUE,\n"
        "    min_age INT DEFAULT 18,\n"
        "    max_age INT DEFAULT 70,\n"
        "    religion VARCHAR(255) DEFAULT 'Any',\n"
        "    mother_tongue VARCHAR(255) DEFAULT 'Any',\n"
        "    min_income INT DEFAULT 0,\n"
        "    city VARCHAR(255) DEFAULT 'Any',\n"
        "    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE\n"
        ") ENGINE=InnoDB;\n"
        "\n"
        "-- 4. Interests Table (Bilateral Connection Request State Machine)\n"
        "CREATE TABLE interests (\n"
        "    id INT AUTO_INCREMENT PRIMARY KEY,\n"
        "    sender_id INT NOT NULL,\n"
        "    receiver_id INT NOT NULL,\n"
        "    status ENUM('pending', 'accepted', 'declined') DEFAULT 'pending',\n"
        "    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,\n"
        "    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,\n"
        "    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,\n"
        "    FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE,\n"
        "    UNIQUE KEY unique_interest (sender_id, receiver_id)\n"
        ") ENGINE=InnoDB;"
    )
    story.append(make_box(p2_ddl_3))
    story.append(Spacer(1, 4))

    p2_ddl_4 = (
        "-- 5. Messages Table (Peer-to-Peer Chat Logs)\n"
        "CREATE TABLE messages (\n"
        "    id INT AUTO_INCREMENT PRIMARY KEY,\n"
        "    sender_id INT NOT NULL,\n"
        "    receiver_id INT NOT NULL,\n"
        "    message_text TEXT NOT NULL,\n"
        "    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,\n"
        "    read_status TINYINT(1) DEFAULT 0,\n"
        "    FOREIGN KEY (sender_id) REFERENCES users(id) ON DELETE CASCADE,\n"
        "    FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE\n"
        ") ENGINE=InnoDB;\n"
        "\n"
        "-- 6. Blocked Users Table (Bidirectional Privacy Barriers)\n"
        "CREATE TABLE blocked_users (\n"
        "    id INT AUTO_INCREMENT PRIMARY KEY,\n"
        "    blocker_id INT NOT NULL,\n"
        "    blocked_id INT NOT NULL,\n"
        "    reason VARCHAR(255) DEFAULT 'User blocked',\n"
        "    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,\n"
        "    FOREIGN KEY (blocker_id) REFERENCES users(id) ON DELETE CASCADE,\n"
        "    FOREIGN KEY (blocked_id) REFERENCES users(id) ON DELETE CASCADE,\n"
        "    UNIQUE KEY unique_block_pair (blocker_id, blocked_id)\n"
        ") ENGINE=InnoDB;\n"
        "\n"
        "-- Secondary B-Tree Indexes for Query Performance Optimization\n"
        "CREATE INDEX idx_profiles_gender ON profiles(gender);\n"
        "CREATE INDEX idx_profiles_city ON profiles(city);\n"
        "CREATE INDEX idx_interests_status ON interests(status);\n"
        "CREATE INDEX idx_messages_pair ON messages(sender_id, receiver_id);"
    )
    story.append(make_box(p2_ddl_4))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>2.2 Data Insertion into Tables (DML Seed Records):</b>", subhead_style))
    p2_dml = (
        "-- Insert Users (Super Admin and Representative Demographic Profiles)\n"
        "INSERT INTO users (id, email, password_hash, role, status, security_question, security_answer_hash) VALUES\n"
        "(21, 'admin@eternalbond.com', 'scrypt:32768:8:1$adminhash...', 'admin', 'Active', 'Default Admin Question', 'scrypt:32768:8:1$ans...'),\n"
        "(22, 'rohan.mathew@example.com', 'scrypt:32768:8:1$userhash...', 'user', 'Active', 'First school?', 'scrypt:32768:8:1$ans...'),\n"
        "(28, 'sarah.abraham@example.com', 'scrypt:32768:8:1$userhash...', 'user', 'Active', 'First school?', 'scrypt:32768:8:1$ans...');\n"
        "\n"
        "-- Insert Profiles (Kerala Christian Profiles Seed Data)\n"
        "INSERT INTO profiles (user_id, full_name, gender, dob, marital_status, religion, mother_tongue, education, profession, income, city, country, height, bio, avatar_color, avatar_text) VALUES\n"
        "(22, 'Rohan Mathew', 'Male', '1995-05-14', 'Never Married', 'Christian', 'Malayalam', 'B.Tech & MBA', 'Senior Product Manager', 2400000, 'Kochi', 'India', 178.0, 'Tech professional who loves coastal sailing and indie music.', '#1E88E5', 'RM'),\n"
        "(28, 'Dr. Sarah Abraham', 'Female', '1996-08-11', 'Never Married', 'Christian', 'Malayalam', 'MDS Orthodontics', 'Consultant Orthodontist', 2100000, 'Kochi', 'India', 164.0, 'Dental specialist practicing in Ernakulam. Enjoy choral music and peaceful backwaters.', '#C2185B', 'SA');\n"
        "\n"
        "-- Insert Partner Preferences\n"
        "INSERT INTO partner_preferences (user_id, min_age, max_age, religion, mother_tongue, min_income, city) VALUES\n"
        "(22, 24, 31, 'Christian', 'Malayalam', 800000, 'Any'),\n"
        "(28, 27, 34, 'Christian', 'Malayalam', 1200000, 'Any');\n"
        "\n"
        "-- Insert Sample Interests & Messages\n"
        "INSERT INTO interests (sender_id, receiver_id, status) VALUES (22, 28, 'accepted');\n"
        "INSERT INTO messages (sender_id, receiver_id, message_text) VALUES \n"
        "(22, 28, 'Hello Dr. Sarah! Loved reading about your orthodontic practice in Ernakulam.'),\n"
        "(28, 22, 'Hi Rohan! Thank you for connecting. Sailing sounds fascinating!');"
    )
    story.append(make_box(p2_dml))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>2.3 Data Cleaning, NULL Handling & Constraint Validation:</b>", subhead_style))
    p2_clean = (
        "-- 1. Handle NULL income by replacing with 0 using COALESCE\n"
        "UPDATE profiles SET income = COALESCE(income, 0) WHERE income IS NULL;\n"
        "\n"
        "-- 2. Standardize and clean email strings (trimming whitespace and converting to lowercase)\n"
        "UPDATE users SET email = LOWER(TRIM(email));\n"
        "\n"
        "-- 3. Handle NULL Bio or Avatars with safe fallback defaults\n"
        "UPDATE profiles SET bio = 'Profile details pending update.' WHERE bio IS NULL OR bio = '';\n"
        "\n"
        "-- 4. Validate constraints: Verify no candidate has dob set in the future\n"
        "SELECT id, full_name, dob FROM profiles WHERE dob > CURRENT_DATE();"
    )
    story.append(make_box(p2_clean))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>2.4 Basic Queries (SELECT, WHERE, ORDER BY, LIMIT):</b>", subhead_style))
    p2_basic = (
        "-- Find active female candidates in Kerala sorted by income descending\n"
        "SELECT p.id, p.full_name, p.religion, p.city, p.income \n"
        "FROM profiles p\n"
        "JOIN users u ON p.user_id = u.id\n"
        "WHERE p.gender = 'Female' \n"
        "  AND p.city IN ('Kochi', 'Kottayam', 'Trivandrum', 'Kozhikode')\n"
        "  AND u.status = 'Active'\n"
        "ORDER BY p.income DESC\n"
        "LIMIT 5;\n"
        "\n"
        "-- Pattern Matching: Search doctors or engineers by professional designation\n"
        "SELECT full_name, profession, education, city FROM profiles \n"
        "WHERE profession LIKE '%Engineer%' OR profession LIKE '%Doctor%' OR profession LIKE '%Orthodontist%'\n"
        "ORDER BY full_name ASC;"
    )
    story.append(make_box(p2_basic))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>2.5 Aggregate Functions for Data Summaries (COUNT, AVG, MIN, MAX, GROUP BY, HAVING):</b>", subhead_style))
    p2_agg = (
        "-- Demographic summary: Distribution of profiles grouped by religion\n"
        "SELECT religion, \n"
        "       COUNT(*) AS total_profiles,\n"
        "       AVG(income) AS avg_annual_income,\n"
        "       MIN(income) AS min_income,\n"
        "       MAX(income) AS max_income\n"
        "FROM profiles\n"
        "GROUP BY religion\n"
        "HAVING COUNT(*) >= 2\n"
        "ORDER BY avg_annual_income DESC;\n"
        "\n"
        "-- City-level demographic analysis\n"
        "SELECT city, COUNT(*) AS candidates_count, AVG(height) AS avg_height_cm\n"
        "FROM profiles\n"
        "GROUP BY city\n"
        "ORDER BY candidates_count DESC;"
    )
    story.append(make_box(p2_agg))
    story.append(Spacer(1, 8))

    # =========================================================================
    # PHASE 3: DATA QUERYING AND ANALYTICAL OPERATIONS
    # =========================================================================
    story.append(Paragraph("PHASE 3: DATA QUERYING AND ANALYTICAL OPERATIONS", phase_header_style))
    story.append(HRFlowable(width="100%", thickness=1, color=burgundy, spaceAfter=6, spaceBefore=1))

    story.append(Paragraph("<b>3.1 Multi-Table Relational Joins (INNER, LEFT, Multi-Way Joins):</b>", subhead_style))
    p3_joins = (
        "-- 1. Three-Table INNER JOIN: Combine Users, Profiles, and Registered Partner Preferences\n"
        "SELECT u.id AS user_id, u.email, p.full_name, p.gender, p.city, p.income,\n"
        "       pref.min_age, pref.max_age, pref.religion AS preferred_religion\n"
        "FROM users u\n"
        "INNER JOIN profiles p ON u.id = p.user_id\n"
        "INNER JOIN partner_preferences pref ON u.id = pref.user_id\n"
        "WHERE u.status = 'Active'\n"
        "ORDER BY u.id ASC;\n"
        "\n"
        "-- 2. Multi-Table LEFT JOIN: Load complete chat thread with sender and receiver identities\n"
        "SELECT m.id, m.message_text, m.sent_at, m.read_status,\n"
        "       sp.full_name AS sender_name, sp.avatar_color AS sender_color,\n"
        "       rp.full_name AS receiver_name\n"
        "FROM messages m\n"
        "JOIN profiles sp ON m.sender_id = sp.user_id\n"
        "JOIN profiles rp ON m.receiver_id = rp.user_id\n"
        "WHERE (m.sender_id = 22 AND m.receiver_id = 28) \n"
        "   OR (m.sender_id = 28 AND m.receiver_id = 22)\n"
        "ORDER BY m.sent_at ASC;"
    )
    story.append(make_box(p3_joins))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>3.2 Nested Queries & Subqueries (Single-Row, Multi-Row, Correlated):</b>", subhead_style))
    p3_subq = (
        "-- 1. Multi-Row Subquery with NOT IN and Set UNION: Bidirectional Privacy Isolation\n"
        "-- Eliminates candidates who either blocked the user OR were blocked by the user\n"
        "SELECT p.id, p.full_name, p.gender, p.city, p.religion \n"
        "FROM profiles p\n"
        "JOIN users u ON p.user_id = u.id\n"
        "WHERE p.gender = 'Female' \n"
        "  AND u.status = 'Active'\n"
        "  AND p.user_id NOT IN (\n"
        "      SELECT blocked_id AS uid FROM blocked_users WHERE blocker_id = 1\n"
        "      UNION\n"
        "      SELECT blocker_id AS uid FROM blocked_users WHERE blocked_id = 1\n"
        "  );\n"
        "\n"
        "-- 2. Single-Row Subquery: Find profiles whose annual income exceeds platform average\n"
        "SELECT full_name, profession, income \n"
        "FROM profiles \n"
        "WHERE income > (SELECT AVG(income) FROM profiles)\n"
        "ORDER BY income DESC;\n"
        "\n"
        "-- 3. Correlated Subquery: Retrieve each user's latest dispatched message\n"
        "SELECT u.id, u.email,\n"
        "       (SELECT message_text FROM messages \n"
        "        WHERE sender_id = u.id \n"
        "        ORDER BY sent_at DESC LIMIT 1) AS last_sent_message\n"
        "FROM users u WHERE u.role != 'admin';"
    )
    story.append(make_box(p3_subq))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>3.3 Creation of Database Views for Reusable Analytical Queries:</b>", subhead_style))
    p3_views = (
        "-- View 1: Active Verified Matchmaking Candidates with calculated Age\n"
        "CREATE OR REPLACE VIEW view_active_candidates AS\n"
        "SELECT p.id AS profile_id, p.user_id, p.full_name, p.gender,\n"
        "       TIMESTAMPDIFF(YEAR, p.dob, CURDATE()) AS calculated_age,\n"
        "       p.marital_status, p.religion, p.mother_tongue, p.education,\n"
        "       p.profession, p.income, p.city, p.avatar_color, p.avatar_text\n"
        "FROM profiles p\n"
        "JOIN users u ON p.user_id = u.id\n"
        "WHERE u.status = 'Active' AND u.role != 'admin';\n"
        "\n"
        "-- View 2: Mutual Connections (Accepted bilateral interests)\n"
        "CREATE OR REPLACE VIEW view_mutual_connections AS\n"
        "SELECT i.id AS connection_id, \n"
        "       i.sender_id, sp.full_name AS sender_name,\n"
        "       i.receiver_id, rp.full_name AS receiver_name,\n"
        "       i.updated_at AS connected_since\n"
        "FROM interests i\n"
        "JOIN profiles sp ON i.sender_id = sp.user_id\n"
        "JOIN profiles rp ON i.receiver_id = rp.user_id\n"
        "WHERE i.status = 'accepted';\n"
        "\n"
        "-- Querying from reusable views\n"
        "SELECT * FROM view_active_candidates WHERE calculated_age BETWEEN 25 AND 30 AND city = 'Kochi';\n"
        "SELECT * FROM view_mutual_connections WHERE sender_id = 22 OR receiver_id = 22;"
    )
    story.append(make_box(p3_views))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>3.4 Query Execution Behavior & Performance Analysis (EXPLAIN Statement):</b>", subhead_style))
    p3_explain = (
        "-- Query Execution Plan Analysis using EXPLAIN:\n"
        "EXPLAIN SELECT p.id, p.full_name, p.gender, p.city \n"
        "FROM profiles p \n"
        "WHERE p.gender = 'Female' AND p.city = 'Kochi';\n"
        "\n"
        "-- Execution Behavior Explanation:\n"
        "-- 1. Without Index: The DBMS performs a full-table scan (type: ALL), inspecting every row (rows: N).\n"
        "-- 2. With B-Tree Index (idx_profiles_gender, idx_profiles_city): The execution engine switches to\n"
        "--    type: 'ref' using key 'idx_profiles_gender'. Filtered rows reduce from 33 to a small subset,\n"
        "--    decreasing I/O disk buffer reads and achieving sub-millisecond query response time."
    )
    story.append(make_box(p3_explain))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>3.5 Stored Procedures & User-Defined Functions for Repeated Tasks:</b>", subhead_style))
    p3_proc = (
        "DELIMITER //\n"
        "-- 1. Stored Function: Dynamically compute age from Date of Birth\n"
        "CREATE FUNCTION fn_CalculateAge(p_dob DATE) \n"
        "RETURNS INT DETERMINISTIC\n"
        "BEGIN\n"
        "    RETURN TIMESTAMPDIFF(YEAR, p_dob, CURDATE());\n"
        "END //\n"
        "\n"
        "-- 2. Stored Procedure: Express Interest with automated validation\n"
        "CREATE PROCEDURE sp_ExpressInterest(\n"
        "    IN p_sender_id INT, \n"
        "    IN p_receiver_id INT, \n"
        "    OUT p_result VARCHAR(50)\n"
        ")\n"
        "BEGIN\n"
        "    -- Validate that user is not expressing interest in themselves\n"
        "    IF p_sender_id = p_receiver_id THEN\n"
        "        SET p_result = 'ERROR: Self-match disallowed';\n"
        "    ELSE\n"
        "        -- Insert or ignore duplicate requests\n"
        "        INSERT INTO interests (sender_id, receiver_id, status)\n"
        "        VALUES (p_sender_id, p_receiver_id, 'pending')\n"
        "        ON DUPLICATE KEY UPDATE updated_at = CURRENT_TIMESTAMP;\n"
        "        SET p_result = 'SUCCESS: Interest registered';\n"
        "    END IF;\n"
        "END //\n"
        "DELIMITER ;\n"
        "\n"
        "-- Invoking Stored Function and Stored Procedure\n"
        "SELECT full_name, fn_CalculateAge(dob) AS age FROM profiles WHERE user_id = 22;\n"
        "CALL sp_ExpressInterest(22, 28, @result);\n"
        "SELECT @result;"
    )
    story.append(make_box(p3_proc))
    story.append(Spacer(1, 8))

    # =========================================================================
    # PHASE 4: DATA INTEGRITY AND TRANSACTION HANDLING
    # =========================================================================
    story.append(Paragraph("PHASE 4: DATA INTEGRITY AND TRANSACTION HANDLING", phase_header_style))
    story.append(HRFlowable(width="100%", thickness=1, color=burgundy, spaceAfter=6, spaceBefore=1))

    story.append(Paragraph("<b>4.1 Transaction Commands (START TRANSACTION, COMMIT, ROLLBACK, SAVEPOINT):</b>", subhead_style))
    p4_tcl = (
        "-- Demonstration of TCL commands with SAVEPOINT and error handling:\n"
        "START TRANSACTION;\n"
        "\n"
        "-- Step 1: Create user record\n"
        "INSERT INTO users (email, password_hash, role, status)\n"
        "VALUES ('new.candidate@example.com', 'scrypt:32768:8:1$hash...', 'user', 'Active');\n"
        "SET @new_uid = LAST_INSERT_ID();\n"
        "\n"
        "SAVEPOINT sp_user_created;\n"
        "\n"
        "-- Step 2: Attempt profile insertion\n"
        "INSERT INTO profiles (user_id, full_name, gender, dob, religion, mother_tongue, city)\n"
        "VALUES (@new_uid, 'New Candidate', 'Female', '1998-04-12', 'Christian', 'Malayalam', 'Kochi');\n"
        "\n"
        "-- In case of validation exception, rollback to savepoint or rollback entire transaction:\n"
        "-- ROLLBACK TO SAVEPOINT sp_user_created;\n"
        "-- ROLLBACK;\n"
        "\n"
        "-- If all operations succeed:\n"
        "COMMIT;"
    )
    story.append(make_box(p4_tcl))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>4.2 Demonstration of Atomicity in Multi-Table Operations:</b>", subhead_style))
    p4_atom = (
        "<b>Atomicity Scenario: Complete New User Onboarding Workflow</b><br/>"
        "In a relational matrimonial system, onboarding requires inserting rows across three distinct tables: <code>users</code>, <code>profiles</code>, and <code>partner_preferences</code>. Atomicity guarantees that either all three records are committed, or none are. If an error occurs during preference insertion (e.g. invalid foreign key or database constraint), the entire transaction rolls back, leaving no orphaned user credentials in the database.<br/>"
        "<i>Python / PyMySQL Atomic Implementation:</i><br/>"
        "<code>conn = get_db()<br/>"
        "try:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;cursor = conn.cursor()<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;cursor.execute(\"INSERT INTO users ...\", (email, pw_hash))<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;new_id = cursor.lastrowid<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;cursor.execute(\"INSERT INTO profiles (user_id, ...) VALUES (%s, ...)\", (new_id, ...))<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;cursor.execute(\"INSERT INTO partner_preferences (user_id, ...) VALUES (%s, ...)\", (new_id, ...))<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;conn.commit()  # Atomically persists all 3 records<br/>"
        "except Exception as e:<br/>"
        "&nbsp;&nbsp;&nbsp;&nbsp;conn.rollback() # Restores database to exact pre-transaction state</code>"
    )
    story.append(Paragraph(p4_atom, body_style))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>4.3 Concurrency Control & Isolation Levels (Conceptual Analysis):</b>", subhead_style))
    p4_conc = (
        "<b>1. Concurrency Phenomenon:</b><br/>"
        "• <i>Dirty Read:</i> Transaction T1 modifies a row without committing; T2 reads this uncommitted value. If T1 rolls back, T2 holds invalid data.<br/>"
        "• <i>Non-Repeatable Read:</i> T1 reads a candidate's status; T2 updates the status to 'Frozen' and commits; T1 re-reads and observes different data.<br/>"
        "• <i>Phantom Read:</i> T1 queries candidate count in Kochi; T2 inserts a new Kochi candidate and commits; T1 re-executes and sees extra rows.<br/>"
        "<b>2. InnoDB Concurrency Solutions:</b><br/>"
        "• <i>Multi-Version Concurrency Control (MVCC):</i> InnoDB maintains multiple versions of active records via undo logs, allowing readers to read consistent snapshots without blocking writers.<br/>"
        "• <i>Default Isolation Level:</i> <b>REPEATABLE READ</b>, utilizing Next-Key Locks (Index-record lock + Gap lock) to eliminate dirty, non-repeatable, and phantom reads.<br/>"
        "• <i>Explicit Row Locking:</i> <code>SELECT * FROM users WHERE id = %s FOR UPDATE;</code> locks candidate rows during financial/verification transactions."
    )
    story.append(Paragraph(p4_conc, body_style))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>4.4 Enforcement of Relational Integrity Constraints:</b>", subhead_style))
    p4_integ = (
        "-- 1. Referential Integrity with ON DELETE CASCADE\n"
        "-- Deleting a parent user atomically deletes associated profile, preferences, interests, messages, and blocks\n"
        "DELETE FROM users WHERE id = 10;\n"
        "-- (InnoDB engine automatically purges dependent rows across all 5 child tables)\n"
        "\n"
        "-- 2. Entity Integrity: Primary Key guarantees uniqueness and rejects NULLs\n"
        "-- INSERT INTO users (id, email) VALUES (1, 'duplicate@example.com'); -- FAILS: Error 1062 (Duplicate entry)\n"
        "\n"
        "-- 3. Domain Integrity: ENUM restricts allowed values\n"
        "-- INSERT INTO profiles (gender) VALUES ('InvalidGender'); -- FAILS: Data truncated / check constraint\n"
        "\n"
        "-- 4. User-Defined Integrity: Composite Unique constraint prevents duplicate spam interests\n"
        "-- INSERT INTO interests (sender_id, receiver_id) VALUES (22, 28); -- FAILS on duplicate attempt"
    )
    story.append(make_box(p4_integ))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>4.5 Validation of Final Dataset and Outputs:</b>", subhead_style))
    p4_valid = (
        "-- Verification Query 1: Confirm zero orphaned profile records exist in database\n"
        "SELECT COUNT(*) AS orphaned_profiles \n"
        "FROM profiles \n"
        "WHERE user_id NOT IN (SELECT id FROM users);\n"
        "-- Result: 0 (Referential integrity 100% verified)\n"
        "\n"
        "-- Verification Query 2: Confirm zero orphaned messages or preferences\n"
        "SELECT COUNT(*) AS orphaned_preferences \n"
        "FROM partner_preferences \n"
        "WHERE user_id NOT IN (SELECT id FROM users);\n"
        "-- Result: 0\n"
        "\n"
        "-- Verification Query 3: Confirm all active accounts have complete profiles\n"
        "SELECT u.id, u.email, u.status, p.full_name, p.city \n"
        "FROM users u \n"
        "LEFT JOIN profiles p ON u.id = p.user_id \n"
        "WHERE p.id IS NULL;\n"
        "-- Result: 0 rows (Every user owns a valid profile)\n"
        "\n"
        "-- Verification Query 4: Audit system metrics across all 33 accounts\n"
        "SELECT \n"
        "    (SELECT COUNT(*) FROM users) AS total_users,\n"
        "    (SELECT COUNT(*) FROM profiles) AS total_profiles,\n"
        "    (SELECT COUNT(*) FROM interests WHERE status = 'accepted') AS mutual_connections,\n"
        "    (SELECT COUNT(*) FROM messages) AS total_messages,\n"
        "    (SELECT COUNT(*) FROM blocked_users) AS total_blocks;"
    )
    story.append(make_box(p4_valid))
    story.append(Spacer(1, 12))

    # Concluding signature / summary box
    summary_box_data = [
        [
            Paragraph("<b>PHASES COMPLETION VERIFICATION:</b><br/>"
                      "All four ADBMS Practical Phases—<b>Data Modelling (1)</b>, <b>Database Creation & DDL/DML (2)</b>, "
                      "<b>Analytical Queries, Joins, Views & Procedures (3)</b>, and <b>Integrity & Transaction Management (4)</b>—have been "
                      "successfully designed, executed, and validated on the <b>Eternal Bond</b> matrimonial relational database.",
                      ParagraphStyle('SumBoxText', fontName='Helvetica', fontSize=8.2, leading=11.5, textColor=primary_color, alignment=1))
        ]
    ]
    t_sum = Table(summary_box_data, colWidths=[519])
    t_sum.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#F0FFF4")),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#38A169")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_sum)

    # Build the document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated PDF: {pdf_path}")
    print(f"File size: {os.path.getsize(pdf_path)} bytes")

if __name__ == "__main__":
    build_phases_pdf()
