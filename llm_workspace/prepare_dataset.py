import json
import pandas as pd
import random

def generate_synthetic_data(num_samples=100):
    # Load the merged professors data to get realistic targets
    df = pd.read_csv('../all_professors.csv')
    
    # Pools for generalization
    names = ["Ali Khan", "Sara Ahmed", "Zainab Fatima", "Omar Hassan", "Bilal Raza", "Ayesha Siddiqa"]
    backgrounds = [
        "Computer Science graduate specializing in AI",
        "Data Science enthusiast with focus on Machine Learning",
        "Cybersecurity researcher from a leading technical university",
        "Software Engineer interested in data-driven systems"
    ]
    projects_pool = [
        "CNN-Based Disease Detection in Plants",
        "Autonomous Navigation using Reinforcement Learning",
        "Blockchain Security for IoT Devices",
        "Anomaly Detection in Financial Transactions",
        "Sentiment Analysis for Social Media Data",
        "Optimization of Smart Grid Energy Consumption"
    ]

    dataset = []

    for _ in range(num_samples):
        # Pick random user and professor
        user_name = random.choice(names)
        user_bg = random.choice(backgrounds)
        prof = df.sample(1).iloc[0]
        user_projects = random.sample(projects_pool, 2)
        cgpa = f"{random.uniform(3.0, 4.0):.2f}/4.00"
        
        # Create a "prompt"
        prompts = [
            f"Write a scholarship inquiry email to Professor {prof['name']} at {prof['university']} for {prof['department']}. My name is {user_name}, CGPA {cgpa}, and I worked on {user_projects[0]}.",
            f"As {user_name}, I want to apply for a Master's in {prof['department']} under {prof['name']} at {prof['university']}. My background is {user_bg}.",
            f"Draft an email for a CSC scholarship at {prof['university']}. Targeted Professor {prof['name']} ({prof['department']}). Include my project {user_projects[1]}."
        ]
        
        prompt = random.choice(prompts)
        
        email_content = f"""Dear Professor {prof['name']},

I am {user_name}, a {user_bg}. I am writing to express my strong interest in joining your research group at {prof['university']} for my Master's studies starting in September 2026.

My academic background centers on {prof['department']}. I graduated with {cgpa} and have completed major projects like:
- {user_projects[0]}
- {user_projects[1]}

Your research aligns perfectly with my goals. I am eager to apply for the CSC scholarship under your supervision.

Best Regards,
{user_name}"""

        dataset.append({
            "instruction": "Draft a professional scholarship inquiry email based on the following requirements.",
            "input": prompt,
            "output": email_content
        })

    # Save as JSONL
    with open('fine_tuning_dataset.jsonl', 'w') as f:
        for entry in dataset:
            f.write(json.dumps(entry) + '\n')
            
    print(f"Generated {num_samples} generalized synthetic samples in fine_tuning_dataset.jsonl")

if __name__ == "__main__":
    generate_synthetic_data(500)
