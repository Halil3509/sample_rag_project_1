"""Document indexer for processing and storing documents in PGVector."""
import argparse
import sys
from pathlib import Path
from typing import List
import hashlib
from datetime import datetime

from docling.document_converter import DocumentConverter
from llama_index.core import Document
from llama_index.core.node_parser import SentenceSplitter
from llama_index.embeddings.huggingface import HuggingFaceEmbedding
from llama_index.vector_stores.postgres import PGVectorStore
from llama_index.core import VectorStoreIndex, StorageContext
from llama_index.core.schema import TextNode
from sqlalchemy import create_engine, text
from tqdm import tqdm

import config


class DocumentIndexer:
    """Handles document processing and indexing."""
    
    def __init__(self):
        """Initialize the indexer with necessary components."""
        print("Initializing Document Indexer...")
        
        # Initialize Docling converter
        self.converter = DocumentConverter()
        
        # Initialize embedding model
        print(f"Loading embedding model: {config.EMBEDDING_MODEL}")
        self.embed_model = HuggingFaceEmbedding(
            model_name=config.EMBEDDING_MODEL
        )
        
        # Initialize node parser with sentence splitting
        self.node_parser = SentenceSplitter(
            chunk_size=config.CHUNK_SIZE,
            chunk_overlap=config.CHUNK_OVERLAP,
        )
        
        # Initialize vector store
        print(f"Connecting to PostgreSQL: {config.POSTGRES_HOST}:{config.POSTGRES_PORT}")
        self.vector_store = PGVectorStore.from_params(
            database=config.POSTGRES_DB,
            host=config.POSTGRES_HOST,
            password=config.POSTGRES_PASSWORD,
            port=config.POSTGRES_PORT,
            user=config.POSTGRES_USER,
            table_name=config.VECTOR_STORE_TABLE,
            embed_dim=config.VECTOR_DIMENSION,
        )
        
        # Database engine for metadata
        self.db_engine = create_engine(config.DATABASE_URL)
        
        print("✓ Indexer initialized successfully!\n")
    
    def _get_document_id(self, file_path: Path) -> str:
        """Generate a unique document ID based on file path and content."""
        with open(file_path, 'rb') as f:
            file_hash = hashlib.md5(f.read()).hexdigest()
        return f"{file_path.stem}_{file_hash[:8]}"
    
    def _store_document_metadata(self, doc_id: str, file_path: Path, num_chunks: int):
        """Store document metadata in PostgreSQL."""
        metadata = {
            'file_size': file_path.stat().st_size,
            'file_path': str(file_path.absolute())
        }
        
        with self.db_engine.connect() as conn:
            # Check if document already exists
            result = conn.execute(
                text("SELECT id FROM document_metadata WHERE document_id = :doc_id"),
                {"doc_id": doc_id}
            )
            existing = result.fetchone()
            
            if existing:
                # Update existing record
                conn.execute(
                    text("""
                        UPDATE document_metadata 
                        SET num_chunks = :num_chunks, 
                            indexed_at = :indexed_at,
                            metadata = :metadata
                        WHERE document_id = :doc_id
                    """),
                    {
                        "num_chunks": num_chunks,
                        "indexed_at": datetime.now(),
                        "metadata": str(metadata),
                        "doc_id": doc_id
                    }
                )
            else:
                # Insert new record
                conn.execute(
                    text("""
                        INSERT INTO document_metadata 
                        (document_id, source_file, file_type, num_chunks, metadata)
                        VALUES (:doc_id, :source_file, :file_type, :num_chunks, :metadata)
                    """),
                    {
                        "doc_id": doc_id,
                        "source_file": file_path.name,
                        "file_type": file_path.suffix,
                        "num_chunks": num_chunks,
                        "metadata": str(metadata)
                    }
                )
            conn.commit()
    
    def process_document(self, file_path: Path) -> int:
        """Process a single document and return number of chunks created."""
        try:
            # Generate document ID
            doc_id = self._get_document_id(file_path)
            
            # Convert document using Docling
            result = self.converter.convert(str(file_path))
            
            # Extract text content
            text_content = result.document.export_to_markdown()
            
            if not text_content or len(text_content.strip()) < 10:
                print(f"  ⚠ Skipping {file_path.name}: No meaningful content extracted")
                return 0
            
            # Create LlamaIndex document
            document = Document(
                text=text_content,
                metadata={
                    "source_file": file_path.name,
                    "file_path": str(file_path.absolute()),
                    "document_id": doc_id,
                    "file_type": file_path.suffix,
                }
            )
            
            # Parse into nodes (chunks)
            nodes = self.node_parser.get_nodes_from_documents([document])
            
            # Add additional metadata to each node
            for i, node in enumerate(nodes):
                node.metadata.update({
                    "chunk_id": f"{doc_id}_chunk_{i}",
                    "chunk_index": i,
                    "total_chunks": len(nodes),
                })
            
            # Create index and add to vector store
            storage_context = StorageContext.from_defaults(vector_store=self.vector_store)
            index = VectorStoreIndex(
                nodes=nodes,
                storage_context=storage_context,
                embed_model=self.embed_model,
                show_progress=False
            )
            
            # Store metadata
            self._store_document_metadata(doc_id, file_path, len(nodes))
            
            return len(nodes)
            
        except Exception as e:
            print(f"  ✗ Error processing {file_path.name}: {str(e)}")
            return 0
    
    def process_directory(self, directory_path: Path) -> dict:
        """Process all documents in a directory."""
        # Supported file extensions
        supported_extensions = {'.pdf', '.docx', '.doc', '.txt', '.html', '.htm', '.md'}
        
        # Find all supported files
        files = []
        for ext in supported_extensions:
            files.extend(directory_path.rglob(f"*{ext}"))
        
        if not files:
            print(f"No supported documents found in {directory_path}")
            return {"processed": 0, "failed": 0, "total_chunks": 0}
        
        print(f"Found {len(files)} document(s) to process\n")
        
        # Process each file
        processed = 0
        failed = 0
        total_chunks = 0
        
        for file_path in tqdm(files, desc="Processing documents"):
            tqdm.write(f"Processing: {file_path.name}")
            
            chunks = self.process_document(file_path)
            if chunks > 0:
                processed += 1
                total_chunks += chunks
                tqdm.write(f"  ✓ Created {chunks} chunks")
            else:
                failed += 1
        
        return {
            "processed": processed,
            "failed": failed,
            "total_chunks": total_chunks,
            "total_files": len(files)
        }


def main():
    """Main entry point for the indexer."""
    parser = argparse.ArgumentParser(
        description="Index documents into the RAG system",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py ./documents
  python main.py /path/to/pdfs
  
Supported formats: PDF, DOCX, DOC, TXT, HTML, MD
        """
    )
    parser.add_argument(
        "directory",
        type=str,
        help="Path to directory containing documents to index"
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        default=True,
        help="Recursively process subdirectories (default: True)"
    )
    
    args = parser.parse_args()
    
    # Validate directory
    dir_path = Path(args.directory)
    if not dir_path.exists():
        print(f"Error: Directory '{args.directory}' does not exist")
        sys.exit(1)
    
    if not dir_path.is_dir():
        print(f"Error: '{args.directory}' is not a directory")
        sys.exit(1)
    
    # Initialize indexer
    try:
        indexer = DocumentIndexer()
    except Exception as e:
        print(f"Failed to initialize indexer: {str(e)}")
        sys.exit(1)
    
    # Process documents
    print(f"Indexing documents from: {dir_path.absolute()}\n")
    results = indexer.process_directory(dir_path)
    
    # Print summary
    print("\n" + "=" * 60)
    print("INDEXING SUMMARY")
    print("=" * 60)
    print(f"Total files found:     {results['total_files']}")
    print(f"Successfully processed: {results['processed']}")
    print(f"Failed:                {results['failed']}")
    print(f"Total chunks created:  {results['total_chunks']}")
    print("=" * 60)
    
    if results['processed'] > 0:
        print("\n✓ Indexing completed successfully!")
        print(f"Documents are now searchable in the RAG system.")
    else:
        print("\n⚠ No documents were successfully indexed.")
        sys.exit(1)


if __name__ == "__main__":
    main()

