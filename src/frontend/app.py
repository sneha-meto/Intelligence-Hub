
import gradio as gr
import requests

API_URL = "http://127.0.0.1:8000/ask"


def chat(message, history):
    try:
        response = requests.post(
            API_URL,
            json={"question": message},
            timeout=60
        )

        response.raise_for_status()
        result = response.json()

        answer = result["answer"]

        # Include source references
        sources = result.get("sources", [])

        if sources:
            answer += "\n\n### Sources\n"
            for source in sources:
                answer += (
                    f"- [{source['id']}] "
                    f"[{source['title']}]({source['url']})\n"
                )

        return answer

    except requests.RequestException as e:
        return f"Error connecting to API: {e}"


demo = gr.ChatInterface(
    fn=chat,
    title="IntelliHub",
    description="Ask questions about the indexed FastAPI documentation.",
    examples=[
        "How does dependency injection work in FastAPI?",
        "How do I define a POST endpoint?",
        "How does middleware work?"
    ]
)

if __name__ == "__main__":
    demo.launch()
