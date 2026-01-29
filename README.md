# MusicAI: Agentic AI Music Production

**MusicAI** is a full-stack platform that leverages autonomous AI agents to transform user ideas into high-fidelity music tracks. By orchestrating a distributed architecture between a Spring Boot ecosystem and a FastAPI AI engine, the platform provides a structured, 3-phase production pipeline: **Consultation, Research, and Generation.**

---

## Features

* **Autonomous AI Agent:** Orchestrated with **LangGraph** and **Llama 3.3**, the agent manages the music creation lifecycle, ensuring all technical "pillars" (Vibe, Genre, Topic, Mood) are met before production.
    
    ![Agent Graph](./assets/AgentGraph.png)

* **Research:** Integrated with **Tavily Search API** to automatically research artists or genres mentioned by the user to suggest accurate BPM and instrumentation.

* **High-Fidelity Synthesis:** Powered by the [ACE-Step generative model](https://github.com/ace-step/ACE-Step), translating approved lyrics and technical tags into professional audio tracks.

* **Real-Time Interaction:** Uses **WebSockets** with an asynchronous heartbeat mechanism to provide live status updates and maintain stable connections during heavy AI inference.

* **Secure Library Management:** A robust **Spring Security** layer with **JWT** handles user authentication and a private library for managing generated assets.

---

## Architecture

The project is split into three primary services:

1.  **Frontend (React):** A reactive interface for real-time chat, media playback, and library management.
2.  **Backend (Spring Boot):** Manages user identity, security, relational persistence (PostgreSQL), and the song metadata library.
3.  **AI Engine (FastAPI):** Hosts the LangGraph agentic workflow, manages tool execution (Search/Generation), and streams responses via WebSockets.

![Sequence Diagram](./assets/diagramaSecventiala.png)

---

## Tech Stack

### Backend (Java)
- **Framework:** Spring Boot 3
- **Security:** Spring Security & JWT
- **Persistence:** Spring Data JPA / Hibernate
- **Database:** PostgreSQL

### AI Engine (Python)
- **Framework:** FastAPI
- **Agent Orchestration:** LangChain & LangGraph
- **LLM:** Llama 3.3 (via Groq)
- **Music Model:** ACE-Step
- **Search Tool:** Tavily API

### Frontend (React)
- **State Management:** React Hooks & Context API
- **Communication:** WebSockets (Real-time streaming)
- **Icons:** Lucide React

---

## Future Development

* **Advanced Generation Logic:** Implementing distinct logic paths for lyrics and tag personalization, allowing users to have granular control over the final output, alongside a more robust agentic workflow.
* **Enhanced Data Persistence:** Designing a complex storage system to link chat histories with specific song versions, enabling users to revisit previous contexts and resume production from saved points.
* **Backend-to-FastAPI Direct Link:** Creating the communication between the Spring Boot backend and the FastAPI service to enhance security.

---