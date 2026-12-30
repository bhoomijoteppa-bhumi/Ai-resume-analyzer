"""
Job role definitions, technical skill taxonomy, and sample demo resumes
for the AI Resume Analyzer college project.
"""

JOB_ROLES = {
    "Web Developer": {
        "title": "Web Developer",
        "category": "Frontend & Web Engineering",
        "summary": "Builds responsive, accessible, and interactive web applications using modern frontend and backend web technologies.",
        "required_skills": [
            "HTML",
            "CSS",
            "JavaScript",
            "React",
            "Git",
            "REST API",
            "Responsive Design",
            "SQL",
        ],
        "preferred_skills": [
            "TypeScript",
            "Node.js",
            "Tailwind CSS",
            "Python",
            "Flask",
            "Bootstrap",
            "Testing",
            "Figma",
        ],
        "profile_text": (
            "web developer frontend backend responsive websites html5 css3 javascript "
            "typescript react components hooks state management rest api integration "
            "git version control sql database ui ux accessibility cross browser optimization"
        ),
    },
    "Python Developer": {
        "title": "Python Developer",
        "category": "Backend & Software Engineering",
        "summary": "Designs scalable server-side applications, RESTful APIs, automation pipelines, and database-driven systems in Python.",
        "required_skills": [
            "Python",
            "Flask",
            "Django",
            "SQL",
            "REST API",
            "Git",
            "OOP",
            "PostgreSQL",
        ],
        "preferred_skills": [
            "FastAPI",
            "Docker",
            "Linux",
            "Unit Testing",
            "Redis",
            "Pandas",
            "AWS",
            "CI/CD",
        ],
        "profile_text": (
            "python developer backend software engineer flask django fastapi restful apis "
            "object oriented programming oop sql postgresql database modeling orm "
            "unit testing pytest git docker linux deployment clean architecture"
        ),
    },
    "Data Analyst": {
        "title": "Data Analyst",
        "category": "Business Intelligence & Analytics",
        "summary": "Transforms raw datasets into actionable business insights through SQL querying, statistical analysis, and interactive dashboards.",
        "required_skills": [
            "Python",
            "SQL",
            "Excel",
            "Pandas",
            "Power BI",
            "Data Visualization",
            "Statistics",
            "NumPy",
        ],
        "preferred_skills": [
            "Tableau",
            "Matplotlib",
            "Seaborn",
            "Jupyter",
            "ETL",
            "PostgreSQL",
            "Git",
            "Communication",
        ],
        "profile_text": (
            "data analyst business intelligence analytics sql queries aggregations joins "
            "python pandas numpy data cleaning exploratory data analysis eda statistics "
            "hypothesis testing power bi tableau dashboards excel pivot tables kpi reporting"
        ),
    },
    "Full Stack Developer": {
        "title": "Full Stack Developer",
        "category": "End-to-End Web Architecture",
        "summary": "Develops complete web products across client interfaces, API servers, authentication, databases, and cloud deployment.",
        "required_skills": [
            "HTML",
            "CSS",
            "JavaScript",
            "React",
            "Node.js",
            "Python",
            "SQL",
            "REST API",
            "Git",
        ],
        "preferred_skills": [
            "TypeScript",
            "Flask",
            "MongoDB",
            "PostgreSQL",
            "Docker",
            "AWS",
            "Express",
            "CI/CD",
        ],
        "profile_text": (
            "full stack software developer frontend backend html css javascript typescript "
            "react node express python flask django rest apis authentication jwt "
            "sql postgresql mongodb docker aws cloud deployment git agile"
        ),
    },
    "Machine Learning Engineer": {
        "title": "Machine Learning Engineer",
        "category": "Artificial Intelligence & ML",
        "summary": "Trains, evaluates, and deploys predictive machine learning and NLP models into production applications.",
        "required_skills": [
            "Python",
            "Machine Learning",
            "Scikit-Learn",
            "Pandas",
            "NumPy",
            "Statistics",
            "NLP",
            "Git",
        ],
        "preferred_skills": [
            "TensorFlow",
            "PyTorch",
            "Deep Learning",
            "SQL",
            "Flask",
            "Docker",
            "Data Visualization",
            "AWS",
        ],
        "profile_text": (
            "machine learning engineer artificial intelligence data science python "
            "scikit learn tensorflow pytorch deep learning neural networks nlp "
            "feature engineering model evaluation cross validation pandas numpy flask api"
        ),
    },
    "Cloud & DevOps Engineer": {
        "title": "Cloud & DevOps Engineer",
        "category": "Infrastructure & Automation",
        "summary": "Automates build pipelines, containerized deployments, cloud infrastructure, and system reliability monitoring.",
        "required_skills": [
            "Linux",
            "Docker",
            "Git",
            "CI/CD",
            "AWS",
            "Python",
            "Bash",
            "Networking",
        ],
        "preferred_skills": [
            "Kubernetes",
            "Terraform",
            "Azure",
            "GCP",
            "SQL",
            "REST API",
            "Monitoring",
            "Security",
        ],
        "profile_text": (
            "cloud devops engineer linux administration bash shell scripting python automation "
            "docker containers kubernetes orchestration ci cd github actions jenkins "
            "aws azure gcp terraform infrastructure as code networking security monitoring"
        ),
    },
}


# Canonical skill catalog organized by category.
# Each entry maps a canonical skill name to its category and matching aliases.
SKILL_CATALOG = {
    # Programming Languages
    "Python": {"category": "Programming Languages", "aliases": ["python", "python3"]},
    "JavaScript": {"category": "Programming Languages", "aliases": ["javascript", "js", "ecmascript", "es6"]},
    "TypeScript": {"category": "Programming Languages", "aliases": ["typescript", "ts"]},
    "Java": {"category": "Programming Languages", "aliases": ["java"]},
    "C++": {"category": "Programming Languages", "aliases": ["c++", "cpp"]},
    "C": {"category": "Programming Languages", "aliases": ["c programming", "language c"]},
    "C#": {"category": "Programming Languages", "aliases": ["c#", "csharp"]},
    "SQL": {"category": "Programming Languages", "aliases": ["sql", "t-sql", "pl/sql"]},
    "Bash": {"category": "Programming Languages", "aliases": ["bash", "shell scripting", "shell script"]},
    "PHP": {"category": "Programming Languages", "aliases": ["php"]},
    "Go": {"category": "Programming Languages", "aliases": ["golang", "go language"]},

    # Frontend & UI
    "HTML": {"category": "Frontend & UI", "aliases": ["html", "html5"]},
    "CSS": {"category": "Frontend & UI", "aliases": ["css", "css3"]},
    "React": {"category": "Frontend & UI", "aliases": ["react", "reactjs", "react.js"]},
    "Next.js": {"category": "Frontend & UI", "aliases": ["next.js", "nextjs"]},
    "Angular": {"category": "Frontend & UI", "aliases": ["angular", "angularjs"]},
    "Vue.js": {"category": "Frontend & UI", "aliases": ["vue", "vue.js", "vuejs"]},
    "Tailwind CSS": {"category": "Frontend & UI", "aliases": ["tailwind", "tailwind css", "tailwindcss"]},
    "Bootstrap": {"category": "Frontend & UI", "aliases": ["bootstrap"]},
    "Responsive Design": {"category": "Frontend & UI", "aliases": ["responsive design", "responsive web", "mobile-first", "media queries"]},
    "Figma": {"category": "Frontend & UI", "aliases": ["figma", "ui/ux", "ui ux"]},

    # Backend & APIs
    "Flask": {"category": "Backend & APIs", "aliases": ["flask"]},
    "Django": {"category": "Backend & APIs", "aliases": ["django"]},
    "FastAPI": {"category": "Backend & APIs", "aliases": ["fastapi", "fast api"]},
    "Node.js": {"category": "Backend & APIs", "aliases": ["node.js", "nodejs", "node js"]},
    "Express": {"category": "Backend & APIs", "aliases": ["express", "express.js", "expressjs"]},
    "REST API": {"category": "Backend & APIs", "aliases": ["rest api", "restful", "rest apis", "restful api", "api development"]},
    "GraphQL": {"category": "Backend & APIs", "aliases": ["graphql"]},
    "OOP": {"category": "Backend & APIs", "aliases": ["oop", "object oriented", "object-oriented"]},

    # Databases
    "PostgreSQL": {"category": "Databases", "aliases": ["postgresql", "postgres"]},
    "MySQL": {"category": "Databases", "aliases": ["mysql"]},
    "SQLite": {"category": "Databases", "aliases": ["sqlite"]},
    "MongoDB": {"category": "Databases", "aliases": ["mongodb", "mongo"]},
    "Redis": {"category": "Databases", "aliases": ["redis"]},
    "Firebase": {"category": "Databases", "aliases": ["firebase", "firestore"]},

    # AI, ML & Data
    "Machine Learning": {"category": "AI, ML & Data", "aliases": ["machine learning", "ml"]},
    "Deep Learning": {"category": "AI, ML & Data", "aliases": ["deep learning", "neural networks", "cnn", "rnn"]},
    "NLP": {"category": "AI, ML & Data", "aliases": ["nlp", "natural language processing", "tf-idf", "tfidf"]},
    "Scikit-Learn": {"category": "AI, ML & Data", "aliases": ["scikit-learn", "scikit learn", "sklearn"]},
    "TensorFlow": {"category": "AI, ML & Data", "aliases": ["tensorflow", "keras"]},
    "PyTorch": {"category": "AI, ML & Data", "aliases": ["pytorch"]},
    "Pandas": {"category": "AI, ML & Data", "aliases": ["pandas"]},
    "NumPy": {"category": "AI, ML & Data", "aliases": ["numpy"]},
    "Matplotlib": {"category": "AI, ML & Data", "aliases": ["matplotlib"]},
    "Seaborn": {"category": "AI, ML & Data", "aliases": ["seaborn"]},
    "Power BI": {"category": "AI, ML & Data", "aliases": ["power bi", "powerbi"]},
    "Tableau": {"category": "AI, ML & Data", "aliases": ["tableau"]},
    "Excel": {"category": "AI, ML & Data", "aliases": ["excel", "ms excel", "microsoft excel", "pivot tables"]},
    "Statistics": {"category": "AI, ML & Data", "aliases": ["statistics", "statistical analysis", "probability", "hypothesis testing"]},
    "Data Visualization": {"category": "AI, ML & Data", "aliases": ["data visualization", "dashboards", "data storytelling"]},
    "Jupyter": {"category": "AI, ML & Data", "aliases": ["jupyter", "jupyter notebook"]},
    "ETL": {"category": "AI, ML & Data", "aliases": ["etl", "data pipeline", "data pipelines"]},

    # Cloud & DevOps
    "Docker": {"category": "Cloud & DevOps", "aliases": ["docker", "containers", "containerization"]},
    "Kubernetes": {"category": "Cloud & DevOps", "aliases": ["kubernetes", "k8s"]},
    "AWS": {"category": "Cloud & DevOps", "aliases": ["aws", "amazon web services", "ec2", "s3"]},
    "Azure": {"category": "Cloud & DevOps", "aliases": ["azure", "microsoft azure"]},
    "GCP": {"category": "Cloud & DevOps", "aliases": ["gcp", "google cloud"]},
    "Linux": {"category": "Cloud & DevOps", "aliases": ["linux", "ubuntu", "centos"]},
    "CI/CD": {"category": "Cloud & DevOps", "aliases": ["ci/cd", "cicd", "github actions", "jenkins"]},
    "Terraform": {"category": "Cloud & DevOps", "aliases": ["terraform", "infrastructure as code"]},
    "Networking": {"category": "Cloud & DevOps", "aliases": ["networking", "tcp/ip", "http", "dns"]},
    "Monitoring": {"category": "Cloud & DevOps", "aliases": ["monitoring", "prometheus", "grafana"]},
    "Security": {"category": "Cloud & DevOps", "aliases": ["security", "owasp", "oauth", "jwt"]},

    # Tools & Practices
    "Git": {"category": "Tools & Practices", "aliases": ["git", "github", "gitlab"]},
    "Testing": {"category": "Tools & Practices", "aliases": ["testing", "jest", "cypress", "selenium"]},
    "Unit Testing": {"category": "Tools & Practices", "aliases": ["unit testing", "pytest", "unittest"]},
    "Communication": {"category": "Tools & Practices", "aliases": ["communication", "presentation", "stakeholder"]},
}


ACTION_VERBS = [
    "built",
    "developed",
    "designed",
    "implemented",
    "engineered",
    "created",
    "optimized",
    "improved",
    "automated",
    "deployed",
    "analyzed",
    "architected",
    "led",
    "reduced",
    "increased",
    "integrated",
    "launched",
    "collaborated",
]


SAMPLE_RESUMES = {
    "web_dev": {
        "id": "web_dev",
        "label": "Aarav Sharma — Web Developer",
        "role": "Web Developer",
        "filename": "sample_web_developer.pdf",
        "badge": "Strong Match Demo",
        "text": """AARAV SHARMA
Frontend & Web Developer | Pune, India
Email: aarav.sharma@example.com | Phone: +91 98765 43210
GitHub: github.com/aaravsharma | LinkedIn: linkedin.com/in/aaravsharma

SUMMARY
Detail-oriented Computer Science undergraduate passionate about building responsive, accessible web applications using HTML5, CSS3, JavaScript, React, and Python Flask.

TECHNICAL SKILLS
Frontend: HTML5, CSS3, JavaScript (ES6+), React.js, Tailwind CSS, Bootstrap, Responsive Design, Figma
Backend & Database: Python, Flask, REST API, SQL, MySQL
Tools: Git, GitHub, VS Code, Chrome DevTools

EDUCATION
Bachelor of Technology (B.Tech) in Computer Science & Engineering
Pune Institute of Computer Technology | 2022 - 2026 | CGPA: 8.7 / 10
Higher Secondary Certificate (12th) | 2022 | 91.4%

EXPERIENCE
Web Development Intern — BrightPixel Digital Solutions (May 2025 - Aug 2025)
- Developed 12+ responsive landing pages and reusable React UI components, improving mobile Lighthouse performance by 28%.
- Integrated REST API endpoints for user authentication and dynamic product filtering.
- Collaborated with designers in Figma and managed codebase versions via Git and GitHub.

PROJECTS
1. Smart Campus Portal (React, Flask, SQL)
- Built a full-stack student event and attendance portal serving 450+ students during college tech fest.
- Reduced manual event registration time by 60% using automated form validation and SQL reporting.

2. Weather & Air Quality Dashboard (HTML, CSS, JavaScript, REST API)
- Designed an interactive live weather web app with responsive grid layout and 5-day forecast charts.

CERTIFICATIONS
- Meta Front-End Developer Certificate (2025)
- Responsive Web Design Certification - freeCodeCamp (2024)
""",
    },
    "python_dev": {
        "id": "python_dev",
        "label": "Priya Nair — Python Developer",
        "role": "Python Developer",
        "filename": "sample_python_developer.pdf",
        "badge": "Moderate Match Demo",
        "text": """PRIYA NAIR
Software & Python Developer | Bengaluru, India
Email: priya.nair@example.com | GitHub: github.com/priyanair

PROFILE
Final-year B.Sc. Computer Science student with hands-on experience building Python web backends, automation scripts, and SQL databases.

SKILLS
Languages: Python, SQL, HTML, CSS
Frameworks & Libraries: Flask, Pandas, NumPy, OOP
Databases: SQLite, MySQL
Tools: Git, GitHub, Linux

EDUCATION
Bachelor of Science (B.Sc.) in Computer Science
Christ University, Bengaluru | 2023 - 2026 | GPA: 8.4 / 10

INTERNSHIP EXPERIENCE
Python Backend Intern — CodeCraft Labs (Jan 2026 - Apr 2026)
- Implemented Flask REST API endpoints for an internal inventory management tool.
- Automated CSV data ingestion into SQLite databases, saving 4 hours of manual work weekly.

ACADEMIC PROJECTS
1. AI Resume Screening Prototype (Python, Flask, PyPDF)
- Created a resume text extraction tool using Python and regular expressions.
2. Expense Tracker CLI & Web App (Python, Flask, SQL)
- Built an expense tracking system supporting monthly category summaries.
""",
    },
    "data_analyst": {
        "id": "data_analyst",
        "label": "Rohan Verma — Data Analyst",
        "role": "Data Analyst",
        "filename": "sample_data_analyst.pdf",
        "badge": "High Match Demo",
        "text": """ROHAN VERMA
Data Analyst & BI Enthusiast | Hyderabad, India
Email: rohan.verma@example.com | Phone: +91 91234 56789
LinkedIn: linkedin.com/in/rohanverma | GitHub: github.com/rohanverma

OBJECTIVE
Analytical BCA graduate skilled in SQL, Python, Pandas, NumPy, Excel, and Power BI seeking a Data Analyst role to drive data-informed business decisions.

TECHNICAL SKILLS
Analytics & BI: SQL, Microsoft Excel (Pivot Tables, VLOOKUP), Power BI, Tableau, Data Visualization
Programming & Libraries: Python, Pandas, NumPy, Matplotlib, Seaborn, Jupyter Notebook
Core Concepts: Statistics, Hypothesis Testing, Exploratory Data Analysis (EDA), ETL

EDUCATION
Bachelor of Computer Applications (BCA)
Osmania University | 2022 - 2025 | CGPA: 8.9 / 10

EXPERIENCE
Data Analytics Trainee — InsightMetrics Analytics (Jun 2025 - Dec 2025)
- Cleaned and analyzed 150,000+ e-commerce transaction records using Python (Pandas, NumPy) and SQL.
- Built interactive Power BI executive dashboards tracking regional revenue, churn, and KPI trends.
- Improved weekly reporting turnaround time by 45% through automated SQL queries.

PROJECTS
1. Retail Sales & Customer Churn Analysis (Python, Pandas, SQL, Power BI)
- Identified top 3 customer churn drivers across 12,000 customer accounts using statistical correlation.
2. COVID-19 & Healthcare Trend Explorer (Python, Matplotlib, Excel)
- Created interactive visual reports summarizing multi-year regional trends.

CERTIFICATIONS
- Google Data Analytics Professional Certificate (2025)
- Microsoft Certified: Power BI Data Analyst Associate Prep (2025)
""",
    },
}
