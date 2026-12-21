import asyncio
import json
import logging

import aio_pika

from app.core.config import settings
from app.core.session import SessionLocal

from app.api.workers import process_document


logger = logging.getLogger(__name__)


async def handle_message(message: aio_pika.IncomingMessage):

    # Message processing starts here
    async with message.process(requeue=False):

        # 1. Read message from RabbitMQ
        payload = json.loads(
            message.body.decode("utf-8")
        )

        logger.info(
            f"Received document task: {payload}"
        )

        # 2. Create database session
        with SessionLocal() as db:

            # 3. Call your existing worker function
            await process_document(payload, db)

        logger.info(
            "Document task completed successfully"
        )


async def start_consumer():

    # 1. Connect to RabbitMQ
    connection = await aio_pika.connect_robust(
        settings.RABBITMQ_URL
    )

    # 2. Create channel
    channel = await connection.channel()

    # 3. Control message delivery
    await channel.set_qos(
        prefetch_count=1
    )

    # 4. Declare queue
    queue = await channel.declare_queue(
        "document_ingestion",
        durable=True
    )

    logger.info(
        "Document worker is waiting for messages..."
    )

    # 5. Start consuming messages
    await queue.consume(handle_message)

    # Keep worker alive
    await asyncio.Future()


if __name__ == "__main__":
    print("going to start worker ")
    logging.basicConfig(
        level=logging.INFO
    )

    try:
        asyncio.run(start_consumer())

    except KeyboardInterrupt:
        logger.info("Worker stopped")