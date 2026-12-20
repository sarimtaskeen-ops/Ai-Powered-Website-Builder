# AI Website Builder - Asan Roman Urdu Guide

## Ye project kya karta hai?

User ek website ka idea deta hai, misal ke taur par:

> Software developer ke liye modern portfolio website banao.

Project phir do AI agents se kaam karwata hai:

1. **Requirement Agent** user ki baat samajh kar website ki clear requirements banata hai.
2. **React Agent** un requirements ko use karke React website ka code likhta hai.

Yani simple flow:

```text
User ka idea
    -> Requirement Agent
    -> Website requirements
    -> React Agent
    -> React code
```

## Is project mein kaun kya karta hai?

Is project mein do alag cheezen hain:

### ChatGroq: asal AI model

`ChatGroq` wo language model hai jo text samajhta aur generate karta hai. Is
project mein model `openai/gpt-oss-120b` configure hai. Groq API request process
karti hai aur model ka jawab return karti hai.

### LangChain: agent ka framework

LangChain model ko application ke workflow ke saath connect karta hai. Ye
system prompt, user messages, agent execution aur final response ko ek standard
interface mein manage karta hai.

Simple misaal:

```text
ChatGroq = AI ka brain
LangChain = brain ko role aur workflow dene wala framework
Agent = ek specific role wala AI worker
```

## LangChain kahan use ho raha hai?

Pehle code mein `ChatGroq` model ko direct `llm.invoke()` se call kiya ja raha tha. Is ka matlab tha ke normal LLM call ho rahi thi, proper LangChain Agent nahi.

Ab `backend/llm.py` mein LangChain ka `create_agent()` use ho raha hai:

```python
agent = create_agent(
    model=llm,
    tools=[],
    system_prompt=system_prompt,
)
```

Phir user ka prompt agent ko messages ki form mein diya jata hai:

```python
result = agent.invoke({
    "messages": [
        {"role": "user", "content": prompt}
    ]
})
```

Agent ka final jawab messages mein se nikala jata hai aur next agent ko diya jata hai.

### `run_agent()` ka step-by-step kaam

`run_agent(prompt, system_prompt)` ko do cheezen milti hain:

1. `system_prompt`: agent ka role, jaise Requirement Analyst ya React Developer.
2. `prompt`: current task aur user ki requirements.

Phir ye steps hote hain:

1. LangChain `create_agent()` se agent banata hai.
2. Agent ko Groq ka `ChatGroq` model diya jata hai.
3. User prompt ko `messages` format mein agent ko diya jata hai.
4. Agent model se response leta hai.
5. `result["messages"][-1].content` se final text return hota hai.

Is common function ka faida ye hai ke dono agents ka model-call logic duplicate
nahi hota. Har agent sirf apna role aur apna prompt define karta hai.

## Complete execution flow

### Step 1: user input

`main.py` user se website ka idea leta hai:

```text
Create a modern portfolio website for a software developer.
```

### Step 2: initial state

`orchestrator.py` ek shared state banata hai:

```python
{
    "user_requirement": "Create a portfolio website",
    "requirements": "",
    "react_code": "",
}
```

State ek shared bag ki tarah hai jisme pehla agent apna output rakhta hai aur
doosra agent us output ko read karta hai.

### Step 3: Requirement Agent

Requirement Agent user ke idea ko structured requirements mein convert karta hai.
Is ka system role hai:

```text
Tum Requirement Analysis Agent ho.
Website request ko analyze karo aur clear requirements return karo.
```

Ye agent `requirements` field update karta hai. Ye React code nahi banata.

### Step 4: React Agent

React Agent updated state se `requirements` read karta hai. Is ka system role hai:

```text
Tum senior React developer ho.
Requirements ke basis par complete React code banao.
```

Ye agent generated code ko `react_code` field mein save karta hai.

### Step 5: final result

`orchestrator.run_workflow()` final state return karta hai:

```python
{
    "user_requirement": "...",
    "requirements": "structured requirements...",
    "react_code": "complete React code...",
}
```

## Files ka kaam

### `llm.py`

- Groq ka ChatGroq model initialize karta hai.
- `run_agent()` LangChain agent create karke prompt run karta hai.
- Har specialist agent isi common function ko use karta hai.

### `agents/requirement_agent.py`

- User requirement read karta hai.
- Website ka purpose, pages, features, design aur mobile requirements likhta hai.
- Result ko `state["requirements"]` mein save karta hai.

### `agents/react_agent.py`

- Requirement Agent ka output read karta hai.
- Us bunyaad par complete React code generate karta hai.
- Result ko `state["react_code"]` mein save karta hai.

### `state.py`

Ye shared data ka structure batata hai:

- `user_requirement`: user ka original idea
- `requirements`: Requirement Agent ka output
- `react_code`: React Agent ka output

### `orchestrator.py`

Dono agents ka order control karta hai:

1. Pehle Requirement Agent
2. Phir React Agent

Is file mein `run_workflow()` main entry point hai. Agar future mein validation,
file creation ya review agent add karna ho to unka order yahin control hoga.

### `main.py`

Command line se user ka input leta hai aur complete workflow run karta hai.

### `requirements.txt`

Project ki Python dependencies rakhta hai, jaise LangChain, LangChain Groq aur dotenv.

## LangChain Agent aur normal LLM call mein farq

Normal model call mein application seedha model ko prompt bhejti hai:

```python
response = llm.invoke(prompt)
```

LangChain agent approach mein model ko ek role aur execution interface milta hai:

```python
agent = create_agent(
    model=llm,
    tools=[],
    system_prompt=system_prompt,
)
response = agent.invoke({"messages": messages})
```

Is structure ki wajah se baad mein tools, structured output, memory ya multiple
steps add karna asan hota hai. Current project mein agent ka role aur workflow
already LangChain ke through defined hai.

## `tools=[]` ka matlab

Abhi `tools=[]` ka matlab hai ke agents ke paas koi external action tool nahi.
Wo sirf model se text generate karte hain. Isliye current program generated
React code terminal par print karta hai, lekin khud React files nahi banata.

Future mein tools ki list kuch is tarah ho sakti hai:

```python
tools = [create_file_tool, run_tests_tool, preview_tool]
agent = create_agent(model=llm, tools=tools, system_prompt=system_prompt)
```

Tool add hone ke baad agent zaroorat ke mutabiq file create, test ya preview
run kar sakega. Tools ko limited aur safe permissions ke saath banana chahiye.

## Project chalane ka tareeqa

PowerShell mein:

```powershell

cd "C:\Users\ih\Desktop\Ai project\backend"
.\venv\Scripts\Activate.ps1
python main.py
Let's switch to the old venv

From:

C:\Users\ih\Desktop\Ai project\backend

run:

deactivate

Then activate the old environment:

.\venv\Scripts\activate
Phir prompt aaye ga:

```text
What React website should be built?
```

Apna idea likhein. Program pehle requirements aur phir React code print karega.

### Environment setup agar `.venv` pehli dafa banani ho

```powershell
cd "d:\Projects\Ai project\Ai project\backend"
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
```

`.env` file mein ye variable available hona chahiye:

```text
GROQ_API_KEY=your_groq_api_key
```

Real API call ke liye internet connection, valid Groq key aur installed
dependencies zaroori hain.

## Tests chalana

```powershell
python -m pytest -p no:langsmith -q
```

Tests real API call nahi karte. Wo fake responses use karke check karte hain ke agents aur orchestrator ka flow sahi hai.

Current tests ye verify karte hain:

- LLM wrapper agent runner ko call karta hai.
- Requirement Agent state mein requirements save karta hai.
- Orchestrator Requirement Agent ke baad React Agent ko call karta hai.

Tests ke waqt fake responses use hote hain, isliye API credits consume nahi hote.

## Important security note

`.env` file mein `GROQ_API_KEY` hoti hai. Is file ko GitHub ya kisi public jagah par upload nahi karna chahiye. Agar key share ho gayi ho to Groq dashboard se usay revoke karke nayi key banani chahiye.

## Abhi ki limitation

Agents ke `tools=[]` hain. Is waqt agents sirf model se text/code generate karte hain. Future mein tools add kiye ja sakte hain, misal ke taur par:

- files create karne ka tool
- React project folder banane ka tool
- code test karne ka tool
- browser preview check karne ka tool

Tab React Agent sirf code print nahi karega, balki actual files bhi create aur test kar sakega.

## Agla recommended roadmap

1. React project ka output folder define karna.
2. File creation tool banana.
3. Generated code ko temporary folder mein save karna.
4. `npm install` aur tests run karna.
5. Errors ko React Agent ke paas review ke liye bhejna.
6. Browser preview ya screenshot validation add karna.

Is tarah project sirf code generate karne ke bajaye ek complete website-building
agent ban jayega.
