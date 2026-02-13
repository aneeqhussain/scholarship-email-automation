# ⚡ Ultra-Fast LLM Fine-tuning (30 Minutes)

Complete fine-tuning in **20-30 minutes** on CPU using GPT-2 Small (124M parameters).

## 🎯 Quick Start

### Option 1: Direct Python (Fastest)

```bash
# Install dependencies
pip install -r requirements_fast.txt

# Run training (20-30 minutes)
python finetune_fast.py

# Test the model
python test_model.py
```

### Option 2: Docker Container

```bash
# Build and run in one command
docker-compose up --build

# Or manually:
docker build -t llm-finetune .
docker run -v ${PWD}/scholarship-email-assistant-fast:/app/scholarship-email-assistant-fast llm-finetune
```

## ⏱️ Time Breakdown

| Step | Time | Description |
|------|------|-------------|
| Setup | 2-3 min | Load model & dataset |
| Training | 15-20 min | Fine-tune on CPU |
| Saving | 1-2 min | Save model |
| **Total** | **20-30 min** | Complete process |

## 📊 Model Comparison

| Model | Parameters | Training Time | Quality | Use Case |
|-------|------------|---------------|---------|----------|
| **GPT-2 Small** | 124M | 20-30 min | Good | **This script** |
| TinyLlama | 1.1B | 6-12 hours | Better | CPU training |
| Llama 3 8B | 8B | 2-3 hours | Best | GPU required |

## 🚀 What This Does

1. **Loads GPT-2 Small** (124M parameters - very fast)
2. **Uses 200 training samples** (subset for speed)
3. **Trains for 50 steps** (~20 minutes)
4. **Saves fine-tuned model** ready to use

## 📝 Usage After Training

```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load your model
model = AutoModelForCausalLM.from_pretrained("scholarship-email-assistant-fast")
tokenizer = AutoTokenizer.from_pretrained("scholarship-email-assistant-fast")

# Generate email
prompt = """### Instruction: Write a professional email to a professor
### Input: Professor: Dr. Smith, University: MIT, Field: AI
### Response:"""

inputs = tokenizer(prompt, return_tensors="pt")
outputs = model.generate(**inputs, max_length=400)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

## 🐳 Docker Details

### Build Image
```bash
docker build -t llm-finetune .
```

### Run Training
```bash
docker run -v ${PWD}/scholarship-email-assistant-fast:/app/scholarship-email-assistant-fast llm-finetune
```

### Run with Docker Compose
```bash
# Start training
docker-compose up

# Run in background
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down
```

### Resource Allocation
The `docker-compose.yml` allocates:
- **CPU**: 2-4 cores
- **RAM**: 4-8GB

Adjust in `docker-compose.yml` if needed:
```yaml
deploy:
  resources:
    limits:
      cpus: '4'
      memory: 8G
```

## 🔧 Customization

### Use More Training Data
Edit `finetune_fast.py` line 38:
```python
max_samples = 500  # Increase from 200 (will take longer)
```

### Train Longer
Edit `finetune_fast.py` line 96:
```python
max_steps=100,  # Increase from 50 (better quality, more time)
```

### Longer Sequences
Edit `finetune_fast.py` line 70:
```python
max_length=512,  # Increase from 256 (better quality, more time)
```

## ⚠️ Trade-offs

**This fast version:**
- ✅ Completes in 30 minutes
- ✅ Works on any CPU
- ✅ No GPU needed
- ⚠️ Smaller model (124M vs 8B parameters)
- ⚠️ Uses subset of data (200 samples)
- ⚠️ Lower quality than GPU training

**For better quality:**
- Use `finetune_llm_cpu.py` (6-12 hours, TinyLlama 1.1B)
- Use Google Colab with GPU (2-3 hours, Llama 3 8B)

## 🧪 Testing

After training, test with:
```bash
python test_model.py
```

This will generate 3 sample emails to verify the model works.

## 📁 Output Files

After training, you'll have:
```
scholarship-email-assistant-fast/
├── config.json              # Model configuration
├── pytorch_model.bin        # Trained weights
├── tokenizer_config.json    # Tokenizer settings
├── vocab.json              # Vocabulary
├── merges.txt              # BPE merges
└── training_info.json      # Training metadata
```

## 🐛 Troubleshooting

### Out of Memory
Reduce batch size in `finetune_fast.py`:
```python
per_device_train_batch_size=2,  # Reduce from 4
```

### Taking Too Long
Reduce max_steps:
```python
max_steps=25,  # Reduce from 50
```

### Docker Issues
```bash
# Check Docker is running
docker --version

# Clean up old containers
docker system prune -a

# Rebuild from scratch
docker-compose build --no-cache
```

## 💡 Tips

1. **Close other apps** to free RAM
2. **Use SSD** for faster model loading
3. **Monitor with** `htop` or Task Manager
4. **Test first** with 25 steps, then increase

## 🎯 Expected Results

After 30 minutes, you'll have a working model that can:
- Generate professional emails
- Follow instruction-input-response format
- Customize content based on professor/university info
- Maintain professional tone

Quality won't match GPT-4, but it's good enough for:
- Email drafts (that you review/edit)
- Template generation
- Quick prototyping

## 📚 Next Steps

1. ✅ Run `python finetune_fast.py`
2. ✅ Wait 20-30 minutes
3. ✅ Test with `python test_model.py`
4. ✅ Integrate into your app
5. 🔄 Optionally: Fine-tune longer for better quality

## 🆘 Need Help?

- **Too slow?** Reduce `max_samples` or `max_steps`
- **Out of memory?** Reduce `batch_size`
- **Poor quality?** Increase `max_steps` or use larger model
- **Want better?** Use Google Colab with GPU

---

**Ready to start?** Just run:
```bash
python finetune_fast.py
```

And grab a coffee! ☕
