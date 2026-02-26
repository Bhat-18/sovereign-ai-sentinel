import json
import time
import random
from kafka import KafkaProducer
from faker import Faker

# Initialize Faker with the Australian locale
fake = Faker('en_AU')

# Setup Kafka Producer using your Aiven credentials
producer = KafkaProducer(
    bootstrap_servers='kafka-2ed2973-bhanuprakashbhat-18.j.aivencloud.com:24834', # (Keep your real URL here!)
    security_protocol="SSL",
    ssl_cafile="kafka_certs/ca.pem",
    ssl_certfile="kafka_certs/service.cert",
    ssl_keyfile="kafka_certs/service.key",
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

def generate_chat_log():
    """Generates a fake customer service chat."""
    is_leaky = random.choice([True, False])
    
    if is_leaky:
        # High Risk: Leaking TFN and a generated 10-digit Medicare number
        fake_medicare = random.randint(2000000000, 6999999999)
        message = f"Hi, my name is {fake.name()}. My Tax File Number is {fake.ssn()} and my Medicare number is {fake_medicare}."
        risk_level = "HIGH"
    else:
        # Low Risk: Standard support query
        message = f"Hello, I need help resetting my password. My username is {fake.user_name()}."
        risk_level = "LOW"

    return {
        "event_id": fake.uuid4(),
        "timestamp": time.time(),
        "ip_address": fake.ipv4(),
        "chat_message": message,
        "injected_risk": risk_level
    }

print("Starting the PII Data Stream...")
topic_name = "customer-chats" 

try:
    while True:
        chat_event = generate_chat_log()
        print(f"Sending event: {chat_event['event_id']} - Risk: {chat_event['injected_risk']}")
        
        # Send the payload to Aiven Kafka
        producer.send(topic_name, chat_event)
        producer.flush()
        
        # Pause briefly to simulate real-time human traffic
        time.sleep(random.uniform(0.5, 2.0))
except KeyboardInterrupt:
    print("\nStream stopped.")