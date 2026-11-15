FROM python:3.11-slim

LABEL maintainer="Subrat Sahu <subratsahu195@gmail.com>"
LABEL project="PHANTASM - Active Cyber Deception Mesh"

WORKDIR /app

# Copy project files
COPY . /app

# Expose all deceptive ports
EXPOSE 8088 2222 6379 9000

# Run PHANTASM Active Defense Mesh
CMD ["python", "run.py", "start", "--host", "0.0.0.0", "--http-port", "8088", "--ssh-port", "2222", "--redis-port", "6379", "--tarpit-port", "9000"]
