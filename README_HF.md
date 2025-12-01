---
title: TrialAURA
emoji: 🔬
colorFrom: orange
colorTo: red
sdk: gradio
sdk_version: 4.44.0
app_file: app.py
pinned: false
license: mit
---

# TrialAURA 🔬

**Autonomous Trial Safety & Feasibility Agent for Clinical Trials**

Built for the MCP 1st Birthday Hackathon, TrialAURA uses three Model Context Protocol (MCP) servers to provide comprehensive clinical trial safety analysis:

## Features

- 📄 **Protocol Parsing** (LlamaIndex + Gemini): Extract eligibility criteria from trial protocols
- 👥 **Synthetic Cohorts** (Faker): Generate realistic patient populations for stress-testing
- ⚠️ **Safety Analysis**: Detect eligibility violations and safety risks
- 📝 **Amendment Drafting** (Gemini): Produce regulatory-style protocol amendments
- 🔄 **Recurring Scans** (Blaxel): Schedule automated safety monitoring

## Architecture

Three MCP servers working together:
1. **Protocol RAG MCP** - Document parsing and criteria extraction
2. **Patient Sim MCP** - Synthetic cohort generation
3. **Safety Ops MCP** - Workflow orchestration and monitoring

## Safety Notice

⚠️ All patients are **synthetic** and used purely for safety simulation. This agent operates in a simulation context only and never provides medical advice to real patients.

---

**Built with**: Gemini API · LlamaIndex · Gradio · MCP
