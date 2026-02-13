# Scholarship Email Automation 🎓📧

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.68%2B-green)
![License](https://img.shields.io/badge/License-MIT-purple)

A powerful, AI-driven web application designed to help students automate the process of finding and emailing professors for scholarship opportunities. This tool combines a modern web interface with a fine-tuned LLM backend to generate personalized, high-quality emails.

## 🌟 Key Features

- **AI-Powered Email Generation**: Uses a fine-tuned GPT-2 model (trained on successful scholarship emails) to write personalized drafts based on your profile and the professor's research area.
- **Professor Database & Selection**: Browse, search, and filter a database of professors. Select multiple professors for batch processing.
- **Smart Scheduling**: Schedule emails to be sent at a specific date and time, optimized for recipient engagement.
- **Bulk Sending**: Automate the sending process with Gmail integration.
- **Document Management**: Upload your CV, Transcript, and Research Proposal once and attach them automatically.
- **Robust Validation**: Ensuring data integrity with comprehensive CSV validation and error reporting.

## 🚀 Tech Stack

- **Backend**: Python, FastAPI, Pandas, PyTorch, Transformers
- **Frontend**: HTML5, CSS3 (Modern UI/UX), Vanilla JavaScript
- **AI Model**: GPT-2 (Fine-tuned with LoRA)

## 📂 Project Structure

```
scholarship-email-automation/
├── backend/            # FastAPI application and email logic
│   ├── main.py
│   ├── email_service.py
│   └── requirements.txt
├── webapp/             # Frontend assets
│   ├── index.html
│   ├── style.css
│   └── app.js
├── llm_workspace/      # AI Model training scripts
│   ├── email_generator.py
│   ├── finetune_fast.py
│   └── ...
├── data/               # Sample data
│   └── sample_professors.csv
└── README.md
```

## 🛠️ Installation & Setup

1.  **Clone the Repository**
    ```bash
    git clone https://github.com/yourusername/scholarship-email-automation.git
    cd scholarship-email-automation
    ```

2.  **Set Up Backend**
    ```bash
    cd backend
    pip install -r requirements.txt
    ```

    *Note: You may need to install additional ML dependencies from `llm_workspace/requirements_fast.txt` if you plan to retrain the model.*

3.  **Run the Application**
    ```bash
    # From the root directory
    python backend/main.py
    ```

    The server will start at `http://localhost:8000`.

4.  **Access the Web App**
    Open your browser and navigate to `http://localhost:8000`.

## 📖 Usage Guide

1.  **Profile Setup**: Enter your academic details (GPA, University, Projects).
2.  **Select Professors**: 
    - Use the built-in database or upload your own CSV (see `data/sample_professors.csv` for format).
    - Checks boxes to select one or multiple professors.
3.  **Upload Documents**: Attach your CV and other documents.
4.  **Configure Email**: 
    - Enter your Gmail address and **App Password**.
    - *Tip: Schedule the email for Monday morning for better visibility!*
5.  **Generate & Send**: 
    - Click "Generate" to see the AI preview.
    - Click "Send Batch" to dispatch emails.

## 🔧 AI Model Training (Optional)

If you want to fine-tune the model on your own dataset:
1.  Navigate to `llm_workspace/`.
2.  Add your training data (emails) to `dataset.json`.
3.  Run `python finetune_fast.py`.

## 🤝 Contributing

Contributions are welcome! Please fork the repository and submit a pull request.

## 👤 Author

**Aneeq Hussain**
- AI Researcher | BSc Computer Science (Artificial Intelligence)
- [GitHub](https://github.com/aneeqhussain)
- [LinkedIn](https://linkedin.com/in/aneeq-hussain)

---
*Built with ❤️ for students worldwide.*
