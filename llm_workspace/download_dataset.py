from datasets import load_dataset
import pandas as pd
import os

def download_and_save_dolly():
    print("Downloading databricks/databricks-dolly-15k...")
    dataset = load_dataset("databricks/databricks-dolly-15k", split="train")
    
    # Convert to JSONL for compatibility with our fine-tuning script
    # We want to map 'instruction', 'context', 'response' to our format
    formatted_data = []
    for item in dataset:
        instruction = item.get('instruction', '')
        context = item.get('context', '')
        response = item.get('response', '')
        
        # Combine instruction and context if present
        full_input = f"{instruction}\nContext: {context}" if context else instruction
        
        formatted_data.append({
            "instruction": "Follow the instructions to provide a helpful response.",
            "input": full_input,
            "output": response
        })
    
    output_path = "external_training_data.jsonl"
    with open(output_path, 'w') as f:
        import json
        for entry in formatted_data:
            f.write(json.dumps(entry) + '\n')
            
    print(f"Saved {len(formatted_data)} samples to {output_path}")

if __name__ == "__main__":
    download_and_save_dolly()
