import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling,
)
from peft import LoraConfig, get_peft_model, TaskType
import os

def finetune_model_cpu():
    """
    CPU-optimized fine-tuning for scholarship email assistant.
    Uses a smaller model and CPU-friendly settings.
    """
    
    # 1. Configuration - Using smaller models for CPU
    # Options:
    # - "microsoft/phi-2" (2.7B) - Good balance
    # - "TinyLlama/TinyLlama-1.1B-Chat-v1.0" (1.1B) - Fastest
    # - "facebook/opt-1.3b" (1.3B) - Alternative
    
    model_id = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"  # Smallest, fastest for CPU
    dataset_name = "fine_tuning_dataset.jsonl"
    new_model = "scholarship-email-assistant-cpu"
    
    print(f"🚀 Starting CPU fine-tuning with {model_id}")
    print("⚠️  This will be slow on CPU. Consider using Google Colab for faster training.")
    
    # 2. Load dataset
    print("\n📂 Loading dataset...")
    dataset = load_dataset("json", data_files=dataset_name, split="train")
    print(f"✅ Loaded {len(dataset)} training examples")
    
    # Split into train/validation
    dataset = dataset.train_test_split(test_size=0.1, seed=42)
    train_dataset = dataset["train"]
    eval_dataset = dataset["test"]
    
    # 3. Load tokenizer
    print(f"\n🔤 Loading tokenizer from {model_id}...")
    tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
    
    # Set padding token
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    
    # 4. Load base model (CPU-only, no quantization)
    print(f"\n🤖 Loading model from {model_id}...")
    print("   This may take a few minutes...")
    
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.float32,  # Use float32 for CPU
        device_map="cpu",  # Force CPU
        trust_remote_code=True,
    )
    model.config.use_cache = False  # Required for gradient checkpointing
    
    print(f"✅ Model loaded with {model.num_parameters():,} parameters")
    
    # 5. LoRA Configuration (CPU-friendly)
    print("\n⚙️  Configuring LoRA...")
    peft_config = LoraConfig(
        r=8,  # Reduced from 64 for CPU
        lora_alpha=16,
        lora_dropout=0.1,
        bias="none",
        task_type=TaskType.CAUSAL_LM,
        target_modules=["q_proj", "v_proj"],  # Only target key modules
    )
    
    model = get_peft_model(model, peft_config)
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"✅ LoRA applied - Training {trainable_params:,} parameters")
    
    # 6. Prepare dataset
    def formatting_prompts_func(examples):
        """Format the dataset for training"""
        texts = []
        for i in range(len(examples['instruction'])):
            text = f"""### Instruction: {examples['instruction'][i]}
### Input: {examples['input'][i]}
### Response: {examples['output'][i]}"""
            texts.append(text)
        return {"text": texts}
    
    # Format datasets
    train_dataset = train_dataset.map(
        formatting_prompts_func,
        batched=True,
        remove_columns=train_dataset.column_names
    )
    
    eval_dataset = eval_dataset.map(
        formatting_prompts_func,
        batched=True,
        remove_columns=eval_dataset.column_names
    )
    
    # Tokenize
    def tokenize_function(examples):
        return tokenizer(
            examples["text"],
            truncation=True,
            max_length=512,  # Reduced from 1024 for CPU
            padding="max_length",
        )
    
    print("\n🔄 Tokenizing datasets...")
    train_dataset = train_dataset.map(tokenize_function, batched=True)
    eval_dataset = eval_dataset.map(tokenize_function, batched=True)
    
    # 7. Training arguments (CPU-optimized)
    print("\n⚙️  Setting up training arguments...")
    training_arguments = TrainingArguments(
        output_dir="./results_cpu",
        num_train_epochs=1,  # Reduced from 3 for faster CPU training
        per_device_train_batch_size=1,  # Small batch for CPU
        per_device_eval_batch_size=1,
        gradient_accumulation_steps=4,  # Simulate larger batch
        learning_rate=2e-4,
        weight_decay=0.01,
        logging_steps=10,
        save_steps=50,
        eval_steps=50,
        evaluation_strategy="steps",
        save_total_limit=2,
        fp16=False,  # No mixed precision on CPU
        bf16=False,
        max_grad_norm=1.0,
        warmup_ratio=0.03,
        lr_scheduler_type="cosine",
        report_to="none",  # Disable wandb/tensorboard
        gradient_checkpointing=True,  # Save memory
    )
    
    # 8. Data collator
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False,  # Causal LM, not masked LM
    )
    
    # 9. Initialize Trainer
    print("\n🏋️  Initializing trainer...")
    trainer = Trainer(
        model=model,
        args=training_arguments,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        data_collator=data_collator,
    )
    
    # 10. Train
    print("\n🚀 Starting training...")
    print("=" * 60)
    print("⚠️  WARNING: CPU training is VERY SLOW!")
    print("   Expected time: Several hours to days depending on your CPU")
    print("   You can stop training anytime with Ctrl+C")
    print("=" * 60)
    
    try:
        trainer.train()
        print("\n✅ Training complete!")
        
        # 11. Save model
        print(f"\n💾 Saving model to {new_model}...")
        trainer.model.save_pretrained(new_model)
        tokenizer.save_pretrained(new_model)
        print(f"✅ Model saved successfully!")
        
        # 12. Evaluate
        print("\n📊 Evaluating model...")
        eval_results = trainer.evaluate()
        print(f"Evaluation results: {eval_results}")
        
    except KeyboardInterrupt:
        print("\n⚠️  Training interrupted by user")
        print("💾 Saving checkpoint...")
        trainer.save_model("./checkpoint_interrupted")
        print("✅ Checkpoint saved to ./checkpoint_interrupted")

if __name__ == "__main__":
    print("=" * 60)
    print("CPU-OPTIMIZED LLM FINE-TUNING")
    print("=" * 60)
    print("\n📋 Configuration:")
    print("   • Model: TinyLlama-1.1B (CPU-friendly)")
    print("   • Method: LoRA (Parameter-efficient)")
    print("   • Device: CPU only")
    print("\n⚠️  IMPORTANT:")
    print("   • This will be MUCH slower than GPU training")
    print("   • Estimated time: 4-12 hours on modern CPU")
    print("   • RAM usage: ~4-8GB")
    print("\n💡 For faster training, consider:")
    print("   • Google Colab (free GPU): https://colab.research.google.com")
    print("   • Kaggle Notebooks (free GPU): https://www.kaggle.com/code")
    print("=" * 60)
    
    response = input("\nDo you want to proceed with CPU training? (yes/no): ")
    if response.lower() in ['yes', 'y']:
        finetune_model_cpu()
    else:
        print("\n❌ Training cancelled.")
        print("💡 Consider using finetune_llm.py on Google Colab instead!")
