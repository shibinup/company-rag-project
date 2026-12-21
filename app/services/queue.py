import json
import aio_pika
from aio_pika.pool import Pool
from app.core.config import settings
from fastapi import  HTTPException


QUEUE_NAME = "document_ingestion"

# 1. Define how to create a new connection
async def get_connection() -> aio_pika.abc.AbstractRobustConnection:
    return await aio_pika.connect_robust(settings.RABBITMQ_URL)

# Create a pool of up to 5 connections
connection_pool: Pool = Pool(get_connection, max_size=5)

# 2. Define how to create a channel from the connection pool
async def get_channel() -> aio_pika.Channel:
    async with connection_pool.acquire() as connection:
        return await connection.channel()

# Create a pool of up to 10 reusable channels
channel_pool: Pool = Pool(get_channel, max_size=10)

# 3. Your updated send_to_queue function
async def send_to_queue(payload: dict) -> None:
    print("\n\n\n shibuuuuuuu\n\n\n add to queuue called")
    try:
         async with channel_pool.acquire() as channel:
                # Ensure queue exists
                await channel.declare_queue(QUEUE_NAME, durable=True)
                
                message_body = json.dumps(payload).encode()
                
                await channel.default_exchange.publish(
                    aio_pika.Message(
                        body=message_body,
                        delivery_mode=aio_pika.DeliveryMode.PERSISTENT,
                        content_type="application/json",
                    ),
                    routing_key=QUEUE_NAME,
                )
    except Exception as e:
        raise HTTPException(
        status_code=500, 
        detail=f"Saved file, but RabbitMQ failed. Error message: {str(e)}"
    )


