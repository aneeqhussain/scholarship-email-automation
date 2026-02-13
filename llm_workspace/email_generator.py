"""
Email Generator using Fine-tuned LLM
Generates personalized scholarship emails based on user profile and professor information
"""

import os
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from typing import Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailGenerator:
    def __init__(self, model_path: str = "scholarship-email-assistant-fast"):
        """
        Initialize the email generator with a fine-tuned model
        
        Args:
            model_path: Path to the fine-tuned model directory
        """
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self.load_model()
    
    def load_model(self):
        """Load the fine-tuned model and tokenizer"""
        try:
            logger.info(f"Loading model from {self.model_path}...")
            
            # Check if model exists
            if not os.path.exists(self.model_path):
                logger.warning(f"Model not found at {self.model_path}. Using fallback template.")
                return
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                torch_dtype=torch.float32,
                device_map="cpu"
            )
            
            logger.info("Model loaded successfully!")
            
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            logger.warning("Will use template-based generation as fallback")
    
    def generate_email(
        self,
        user_name: str,
        user_email: str,
        user_cgpa: str,
        user_field: str,
        user_graduation_year: str,
        user_university: str,
        user_projects: str,
        professor_name: str,
        professor_university: str,
        professor_department: str,
        professor_field: str,
        max_length: int = 600,
        temperature: float = 0.7
    ) -> Dict[str, str]:
        """
        Generate a personalized scholarship email
        
        Returns:
            Dict with 'subject' and 'body' keys
        """
        
        # Create instruction prompt
        instruction = "Write a professional email to a professor requesting research opportunities and supervision for a Master's program with CSC scholarship"
        
        # Create input context
        input_context = f"""Student: {user_name}
Email: {user_email}
CGPA: {user_cgpa}
Field: {user_field}
Graduation Year: {user_graduation_year}
Current University: {user_university}
Projects/Achievements: {user_projects}

Professor: {professor_name}
University: {professor_university}
Department: {professor_department}
Research Field: {professor_field}"""
        
        # Try LLM generation if model is loaded
        if self.model and self.tokenizer:
            try:
                email_body = self._generate_with_llm(
                    instruction, 
                    input_context, 
                    max_length, 
                    temperature
                )
            except Exception as e:
                logger.error(f"LLM generation failed: {e}")
                email_body = self._generate_with_template(
                    user_name, user_cgpa, user_field, user_graduation_year,
                    user_university, user_projects, professor_name,
                    professor_university, professor_field
                )
        else:
            # Fallback to template
            email_body = self._generate_with_template(
                user_name, user_cgpa, user_field, user_graduation_year,
                user_university, user_projects, professor_name,
                professor_university, professor_field
            )
        
        # Generate subject
        subject = f"Inquiry for Master's Supervision - {user_name} - CSC Scholarship ({professor_field})"
        
        # Add signature
        email_body += f"\n\nBest Regards,\n{user_name}\nEmail: {user_email}\n"
        
        return {
            "subject": subject,
            "body": email_body
        }
    
    def _generate_with_llm(
        self, 
        instruction: str, 
        input_context: str, 
        max_length: int, 
        temperature: float
    ) -> str:
        """Generate email using the fine-tuned LLM"""
        
        # Format prompt in training format
        prompt = f"""### Instruction: {instruction}
### Input: {input_context}
### Response:"""
        
        # Tokenize
        inputs = self.tokenizer(prompt, return_tensors="pt")
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_length=max_length,
                num_return_sequences=1,
                temperature=temperature,
                top_p=0.9,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        
        # Decode
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract only the response part
        if "### Response:" in generated_text:
            response = generated_text.split("### Response:")[1].strip()
        else:
            response = generated_text.strip()
        
        return response
    
    def _generate_with_template(
        self,
        user_name: str,
        user_cgpa: str,
        user_field: str,
        user_graduation_year: str,
        user_university: str,
        user_projects: str,
        professor_name: str,
        professor_university: str,
        professor_field: str
    ) -> str:
        """Fallback template-based generation"""
        
        template = f"""Dear Professor {professor_name},

I am {user_name}, a {user_field} student from {user_university}. I am writing to express my strong interest in joining your research group for my Master's studies starting in September {user_graduation_year}.

My academic background is focused on {professor_field}. I graduated with a CGPA of {user_cgpa} and have worked on several relevant projects:

{user_projects}

Your research at {professor_university} in the field of {professor_field} aligns perfectly with my career goals. I am eager to apply for the Chinese Government Scholarship (CSC) and would be honored to have your supervision.

If my profile aligns with your research interests, could you please consider providing me with an acceptance letter to support my application?

I have attached my CV, degree certificate, and academic transcripts for your review. I am available for an online interview at your convenience.

Thank you for your time and consideration."""
        
        return template


# Singleton instance
_generator = None

def get_email_generator(model_path: str = "scholarship-email-assistant-fast") -> EmailGenerator:
    """Get or create the email generator singleton"""
    global _generator
    if _generator is None:
        _generator = EmailGenerator(model_path)
    return _generator


# Test function
if __name__ == "__main__":
    print("Testing Email Generator...")
    
    generator = get_email_generator()
    
    # Test data
    result = generator.generate_email(
        user_name="Aneeq Hussain",
        user_email="aneeq@example.com",
        user_cgpa="3.57",
        user_field="Artificial Intelligence",
        user_graduation_year="2026",
        user_university="Abdul Wali Khan University",
        user_projects="CNN-Based Chlorophyll Detection System, AI-Driven Aquaculture Monitoring",
        professor_name="Dr. Sarah Chen",
        professor_university="Tsinghua University",
        professor_department="Computer Science",
        professor_field="Artificial Intelligence"
    )
    
    print("\n" + "="*70)
    print("SUBJECT:", result["subject"])
    print("="*70)
    print("\nBODY:")
    print(result["body"])
    print("="*70)
