# Learnings

Voice AI systems should be evaluated as operational systems, not only as demos. The main user experience metric is not final response time; it is time to first useful audio.

Cost tracking also needs usage-level source data. Audio duration, input tokens, output tokens, and TTS character counts make provider simulations possible without replaying requests.

The platform intentionally avoids RAG, vector databases, queues, and distributed infrastructure. That keeps the project focused on the voice pipeline, observability, and provider economics.

