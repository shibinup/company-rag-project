import os
import logging
from typing import List
from docling.document_converter import DocumentConverter
from llama_index.core import Document
from llama_index.core.node_parser import MarkdownNodeParser
from llama_index.core.schema import BaseNode

logger = logging.getLogger(__name__)


class LayoutParser:
    def __init__(self):
        # Initialize once so heavy ML models stay loaded in worker memory
        logger.info("Initializing Docling DocumentConverter...")
        self.converter = DocumentConverter()
        self.node_parser = MarkdownNodeParser()

    def parse_and_chunk(self, file_path: str) -> List[BaseNode]:
        """
        Converts a file (PDF, DOCX, etc.) to Markdown via Docling,
        then splits it into structure-aware LlamaIndex nodes.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found at path: {file_path}")

        logger.info(f"Converting document with Docling: {file_path}")
        
        # 1. Extract layout-aware content and export to Markdown
        result = self.converter.convert(file_path)
        markdown_text = result.document.export_to_markdown()

        if not markdown_text or not markdown_text.strip():
            logger.warning(f"Docling extracted empty markdown for {file_path}")
            return []

        # 2. Wrap Markdown in a LlamaIndex Document
        llama_doc = Document(
            text=markdown_text,
            metadata={"file_path": file_path}
        )

        # 3. Split into chunks based on Markdown headers (#, ##, ###) and tables
        nodes = self.node_parser.get_nodes_from_documents([llama_doc])
        
        logger.info(f"Created {len(nodes)} nodes from {file_path}")
        return nodes
