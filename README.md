# Smart Food AI

## AI-Powered Multi-Platform Food Delivery Price Comparison Assistant

### 1. Project Overview

Smart Food AI is an AI-powered food delivery price comparison application designed to help users compare the same food items from the same restaurant across multiple food delivery platforms.

**Target Platforms:**
- Swiggy
- Zomato
- Ownly
- Toing

The application aims to compare:
- Food item prices
- Delivery charges
- Platform fees
- Packaging charges
- Available coupons
- Credit/debit card offers
- Final payable amounts

It will recommend the most cost-effective ordering option based on user preferences.

### 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React + TypeScript |
| Backend | Node.js + NestJS |
| AI Model | Custom Transformer Encoder |
| AI Framework | PyTorch |
| AI API | Python + FastAPI |
| Tokenizer | Hugging Face Tokenizers |
| RAG | LangChain.js |
| Embeddings | BGE-M3 |
| Vector Database | ChromaDB |
| Relational Database | MySQL |
| Tool Integration | Model Context Protocol (MCP) |
| Containerization | Docker |

### 3. Project Structure

```text
smart-food-ai/
|
|-- frontend/
|   |-- src/
|   |-- package.json
|   |-- vite.config.ts
|
|-- backend/
|   |-- src/
|   |   |-- restaurants/
|   |   |-- comparison/
|   |   |-- offers/
|   |   |-- mcp/
|   |-- package.json
|
|-- ai-service/
|   |-- architecture/
|   |-- data/
|   |-- inference/
|   |-- tokenizer/
|   |-- training/
|   |-- main.py
|   |-- requirements.txt
|
|-- docker-compose.yml
|-- .gitignore
|-- README.md
```

### 4. Prerequisites

Install the following software before setting up the project.

| Software | Version |
|---|---|
| Git | Recent stable version |
| Python | 3.13 |
| Node.js | Compatible LTS version |
| npm | Bundled with Node.js |
| VS Code | Latest stable version |
| Docker Desktop | Optional for initial setup |
| MySQL | Required for backend database integration |

**Note:** The AI service has been tested locally using Python 3.13.17 and PyTorch 2.16.0+cpu.

### 5. Clone the Repository

Open PowerShell or the VS Code terminal.

```powershell
git clone YOUR_REPOSITORY_URL
```

Navigate to the project:

```powershell
cd smart-food-ai
```

Verify the current branch:

```powershell
git branch
```

Check repository status:

```powershell
git status
```

### 6. AI Service Setup

The AI service uses Python, PyTorch, and FastAPI.

#### Step 1: Navigate to the AI service

From the project root:

```powershell
cd ai-service
```

#### Step 2: Verify Python installation

```powershell
python --version
```

Check available Python versions:

```powershell
py --list
```

Expected version:

```text
Python 3.13.x
```

If Python is not installed, download it from:

https://www.python.org/downloads/

#### Step 3: Create a virtual environment

```powershell
py -3.13 -m venv .venv
```

This creates an isolated Python environment inside the `ai-service` directory.

#### Step 4: Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

Expected terminal prefix:

```text
(.venv)
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

#### Step 5: Upgrade pip

```powershell
python -m pip install --upgrade pip
```

#### Step 6: Install dependencies

The `requirements.txt` file contains:

```text
torch
numpy
pandas
tokenizers
scikit-learn
seqeval
fastapi
uvicorn
pytest
```

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

**Note:** Package versions may differ between installations until dependency versions are pinned.

### 7. Verify PyTorch Installation

Check the installed PyTorch version:

```powershell
python -c "import torch; print('PyTorch:', torch.__version__)"
```

Verified development environment output:

```text
PyTorch: 2.16.0+cpu
```

Check CUDA GPU availability:

```powershell
python -c "import torch; print('CUDA available:', torch.cuda.is_available())"
```

Verified development environment output:

```text
CUDA available: False
```

**Important:** CUDA is not mandatory.

The initial custom Transformer Encoder can be developed and trained using CPU-based PyTorch.

### 8. Configure Python Interpreter in VS Code

1. Open VS Code.
2. Press `Ctrl + Shift + P`.
3. Search for `Python: Select Interpreter`.
4. Select the Python interpreter from:

```text
smart-food-ai\ai-service\.venv\Scripts\python.exe
```

This ensures VS Code uses the project's virtual environment.

### 9. AI Model Architecture

We will build a custom Transformer Encoder from scratch using PyTorch.

The model will perform:

1. Intent classification
2. Named Entity Recognition (NER)

Example input:

> Compare Chicken Biryani from Meghana Foods across Swiggy and Zomato under ₹400 using HDFC card.

Expected output:

```json
{
  "intent": "COMPARE_PRICES",
  "entities": {
    "food": "Chicken Biryani",
    "restaurant": "Meghana Foods",
    "platforms": ["Swiggy", "Zomato"],
    "budget": 400,
    "card": "HDFC"
  }
}
```

#### Initial Model Configuration

| Hyperparameter | Value |
|---|---|
| Architecture | Transformer Encoder |
| Vocabulary Size | 4000 |
| Embedding Dimension | 128 |
| Attention Heads | 4 |
| Transformer Layers | 2 |
| Feedforward Dimension | 512 |
| Maximum Sequence Length | 64 |
| Dropout | 0.1 |
| Batch Size | 32 |
| Learning Rate | 0.0003 |
| Optimizer | AdamW |
| Initial Epochs | 20 |

These are initial values and may change during experimentation.

### 10. Model Development Roadmap

The AI model will be implemented in the following stages.

- [ ] Stage 1: Dataset preparation
- [ ] Stage 2: Tokenizer training
- [ ] Stage 3: Token embeddings
- [ ] Stage 4: Positional embeddings
- [ ] Stage 5: Self-attention
- [ ] Stage 6: Multi-head attention
- [ ] Stage 7: Transformer Encoder
- [ ] Stage 8: Intent and NER prediction heads
- [ ] Stage 9: Loss function implementation
- [ ] Stage 10: Backpropagation and optimizer
- [ ] Stage 11: Model training
- [ ] Stage 12: Model evaluation
- [ ] Stage 13: FastAPI inference integration
- [ ] Stage 14: NestJS backend integration
- [ ] Stage 15: React frontend integration
- [ ] Stage 16: MCP and RAG integration

### 11. Current Development Status

**Completed:**

- [x] GitHub repository created
- [x] Monorepo folder structure created
- [x] Frontend, backend, and AI service directories separated
- [x] Python installed
- [x] Python virtual environment created
- [x] Python dependencies installed
- [x] PyTorch installation verified
- [x] CPU-based PyTorch execution verified

**Next Task:**

Prepare the English-language training dataset for intent classification and Named Entity Recognition.

### 12. Git Workflow

All developers should work on feature branches.

#### Create a feature branch

```powershell
git switch main
git pull origin main
git switch -c feature/ai-model
```

#### Commit changes

```powershell
git add .
git commit -m "Implement AI model components"
```

#### Push the feature branch

```powershell
git push -u origin feature/ai-model
```

#### Create a Pull Request

1. Open the GitHub repository.
2. Navigate to Pull Requests.
3. Create a new Pull Request.
4. Select `main` as the base branch.
5. Select your feature branch.
6. Request a review from your teammate.
7. Merge after approval.

**Important:** Avoid pushing directly to `main`.

### 13. Important Development Notes

- Do not commit the `.venv` directory.
- Do not commit API keys or passwords.
- Do not commit large model checkpoints directly to Git.
- Use feature branches for development.
- Keep frontend, backend, and AI service dependencies separate.
- The custom Transformer will be trained using randomly initialized weights.
- Pretrained model weights will not be used for the custom Transformer.
- Real-time platform integrations will depend on permitted API access.

### 14. Upcoming Work

The next development milestone is preparing the dataset for our custom Transformer Encoder.

Initial supported language: **English**

Target entity types:

- FOOD
- RESTAURANT
- BUDGET
- PLATFORM
- CARD
- LOCATION

Target intents:

- SEARCH_FOOD
- COMPARE_PRICES
- FIND_OFFERS
- CHECK_AVAILABILITY
- RECOMMEND_FOOD

---

**Project Status:** Initial environment setup completed. AI model development is the next milestone.