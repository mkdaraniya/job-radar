"""A shared list of common skills, used by the market report and the fact check.

It covers tech and non-tech work. It is not complete: tags that job sites attach to listings
are counted too. Add skills with a pull request.
"""

SKILLS = [
    # languages and frameworks
    "Python", "Java", "JavaScript", "TypeScript", "PHP", "Golang", "Rust", "Ruby", "C#",
    "C++", "Kotlin", "Swift", "Scala", "Dart", "SQL", "Bash",
    "Django", "Flask", "FastAPI", "Laravel", "Symfony", "CodeIgniter", "Yii", "WordPress",
    "Magento", "Shopify", "Drupal", "Ruby on Rails", "Spring", "Spring Boot", ".NET", "ASP.NET",
    "Node.js", "Express.js", "NestJS", "Next.js", "Nuxt", "React", "React Native", "Vue", "Vue.js",
    "Angular", "Svelte", "jQuery", "Tailwind", "Bootstrap", "Flutter", "Electron", "Livewire",
    "Inertia", "GraphQL", "REST API", "gRPC", "WebSockets", "Microservices",
    # data and storage
    "MySQL", "PostgreSQL", "MongoDB", "Redis", "Elasticsearch", "SQLite", "MariaDB", "DynamoDB",
    "Cassandra", "Kafka", "RabbitMQ", "Snowflake", "BigQuery", "Spark", "Airflow", "dbt",
    "Pandas", "NumPy", "Power BI", "Tableau", "Excel", "Looker",
    # cloud and ops
    "AWS", "EC2", "S3", "RDS", "Lambda", "Azure", "GCP", "Docker", "Kubernetes", "Terraform",
    "Ansible", "Jenkins", "GitHub Actions", "GitLab CI", "CI/CD", "Linux", "Nginx", "Apache",
    "Git", "Serverless", "Prometheus", "Grafana",
    # AI and ML
    "Machine Learning", "Deep Learning", "NLP", "LLM", "OpenAI", "Gemini", "LangChain",
    "PyTorch", "TensorFlow", "scikit-learn", "Computer Vision", "RAG",
    # practices and testing
    "Agile", "Scrum", "TDD", "Unit Testing", "PHPUnit", "Pest", "Jest", "Cypress", "Selenium",
    "Playwright", "System Design", "OOP", "Design Patterns", "Payment Gateway", "Stripe",
    "Razorpay", "OAuth", "JWT", "Security", "Performance Optimization",
    # design, product and business
    "Figma", "Photoshop", "Illustrator", "UI/UX", "SEO", "Google Analytics", "Digital Marketing",
    "Content Writing", "Copywriting", "Salesforce", "HubSpot", "SAP", "Tally", "GST",
    "Accounting", "Bookkeeping", "Financial Analysis", "Customer Support", "Sales",
    "Business Development", "Project Management", "Product Management", "Jira", "Communication",
    "Leadership", "Team Management", "Recruitment", "HR", "Operations", "Supply Chain",
]

# Everyday words that are skills but too common to fact-check in a cover letter.
GENERIC = {"Communication", "Leadership", "Team Management", "Operations", "Sales", "Security",
           "HR", "Agile", "Excel", "Git", "SQL", "Accounting", "Recruitment", "Customer Support",
           "Performance Optimization", "Project Management", "Spring"}

