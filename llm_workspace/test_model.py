"""
Test your fine-tuned model
"""

from transformers import AutoModelForCausalLM, AutoTokenizer
import torch

def test_model(model_path="scholarship-email-assistant-fast"):
    """Test the fine-tuned model with sample prompts"""
    
    print("=" * 70)
    print("🧪 TESTING FINE-TUNED MODEL")
    print("=" * 70)
    print(f"\n📂 Loading model from: {model_path}")
    
    # Load model and tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    model = AutoModelForCausalLM.from_pretrained(model_path)
    
    print("✅ Model loaded successfully!\n")
    
    # Test prompts
    test_cases = [
        {
            "instruction": "Write a professional email to a professor requesting research opportunities",
            "input": "Professor: Dr. Sarah Chen, University: Stanford, Field: Machine Learning"
        },
        {
            "instruction": "Write a follow-up email to a professor",
            "input": "Professor: Dr. John Smith, Previous contact: 2 weeks ago, Topic: PhD position"
        },
        {
            "instruction": "Write an email expressing interest in a scholarship",
            "input": "Scholarship: Fulbright, Field: Computer Science, Country: USA"
        }
    ]
    
    print("🔍 Running test cases...\n")
    print("=" * 70)
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n📧 TEST CASE {i}")
        print("-" * 70)
        print(f"Instruction: {test['instruction']}")
        print(f"Input: {test['input']}")
        print("-" * 70)
        
        # Format prompt
        prompt = f"""### Instruction: {test['instruction']}
### Input: {test['input']}
### Response:"""
        
        # Generate
        inputs = tokenizer(prompt, return_tensors="pt")
        
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_length=400,
                num_return_sequences=1,
                temperature=0.7,
                top_p=0.9,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id,
            )
        
        # Decode
        generated_text = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract only the response part
        if "### Response:" in generated_text:
            response = generated_text.split("### Response:")[1].strip()
        else:
            response = generated_text
        
        print(f"\n📝 GENERATED EMAIL:\n")
        print(response)
        print("\n" + "=" * 70)
    
    print("\n✅ Testing complete!")
    print("\n💡 Tips:")
    print("   • Adjust temperature (0.7) for more/less creative outputs")
    print("   • Increase max_length for longer emails")
    print("   • Fine-tune more epochs for better quality")

if __name__ == "__main__":
    import sys
    
    model_path = sys.argv[1] if len(sys.argv) > 1 else "scholarship-email-assistant-fast"
    test_model(model_path)
