# Glossary

Agent flow
:   A Power Automate-style flow that an agent calls as a tool. A good place for approvals and deterministic logic.

Connected agent / child agent
:   An agent that another agent can delegate to. Child agents live inside the parent; connected agents are separate agents.

Data policy (DLP)
:   A Power Platform policy that groups connectors into Business, Non-business and Blocked for an environment.

End-user credentials
:   A tool runs with the signed-in user's identity and permissions, rather than the maker's connection.

External threat detection
:   A Copilot Studio capability (preview) that sends each proposed tool call to a security endpoint, which allows or blocks it.

Generative orchestration
:   The mode in which the model plans which knowledge, tools and topics to use. Required for runtime threat detection.

Maker-provided credentials
:   A tool runs with the connection of the person who built the agent, for every user.

Managed Environments
:   Premium governance features for Power Platform environments, including sharing limits and usage insights.

MCP (Model Context Protocol)
:   An open protocol for exposing tools and data to AI agents. Copilot Studio can consume MCP servers as tools.

UPIA / XPIA
:   User prompt injection attack (the user types it) and cross-domain prompt injection attack (it arrives inside content the agent reads).

*[ASI]: Agentic Security Issue, the identifier prefix of the OWASP Top 10 for Agentic Applications
*[UPIA]: User Prompt Injection Attack
*[XPIA]: Cross-domain Prompt Injection Attack
*[DLP]: Data Loss Prevention
