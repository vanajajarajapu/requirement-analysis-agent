from deepeval.models import DeepEvalBaseLLM
from langchain_ollama import ChatOllama


class LocalJudge(DeepEvalBaseLLM):
    def __init__(self, model_name):
        self.model_name = model_name
        self.model = ChatOllama(model=model_name, base_url='http://localhost:11434', temperature=0, num_ctx=8192, num_predict=1024, client_kwargs={'timeout': 300})
        super().__init__(model_name=model_name)

    def load_model(self):
        return self.model

    def get_model_name(self):
        return self.model_name

    def generate(self, prompt, schema=None):
        if schema is not None:
            return self.model.with_structured_output(schema).invoke(prompt)
        return self.model.invoke(prompt).content

    async def a_generate(self, prompt, schema=None):
        if schema is not None:
            return await self.model.with_structured_output(schema).ainvoke(prompt)
        return (await self.model.ainvoke(prompt)).content
