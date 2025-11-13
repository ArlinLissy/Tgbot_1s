FROM python:3.13-slim
WORKDIR /python-app
COPY . .
RUN pip install aiogram
RUN pip install mistralai
RUN pip install python-dotenv
CMD ["python", "main.py"]