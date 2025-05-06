"""
Perplexity API Service
Provides a service to interact with the Perplexity API.
"""
import os
import json
import logging
import requests
from typing import List, Dict, Any, Optional, Union

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PerplexityService:
    """Service for interacting with Perplexity's AI system"""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the Perplexity service"""
        self.api_key = api_key or os.environ.get("PERPLEXITY_API_KEY")
        self.api_base_url = "https://api.perplexity.ai"
        self.session = requests.Session()
        
        if not self.api_key:
            logger.warning("No Perplexity API key provided. Set PERPLEXITY_API_KEY environment variable.")
    
    def ask(
        self, 
        query: str, 
        system_message: Optional[str] = None,
        model: str = "llama-3.1-sonar-small-128k-online",
        temperature: float = 0.2,
        max_tokens: Optional[int] = None,
        search_recency_filter: str = "month", 
        stream: bool = False
    ) -> Dict[str, Any]:
        """
        Process a query through the Perplexity API
        
        Args:
            query: The query/question to ask
            system_message: Optional system message to set the behavior of the AI
            model: Model to use (default: llama-3.1-sonar-small-128k-online)
            temperature: Controls randomness (0-1)
            max_tokens: Optional maximum tokens in response
            search_recency_filter: Recency filter for search results (day, week, month, etc.)
            stream: Whether to stream responses (default: False)
            
        Returns:
            Dict containing the response
        """
        if not self.api_key:
            logger.error("Cannot process query: No Perplexity API key available")
            raise ValueError("Perplexity API key is required")
        
        # Construct the messages
        messages = []
        
        # Add system message if provided
        if system_message:
            messages.append({
                "role": "system",
                "content": system_message
            })
        else:
            # Default system message
            messages.append({
                "role": "system",
                "content": "Be precise and concise."
            })
        
        # Add user message
        messages.append({
            "role": "user",
            "content": query
        })
        
        # Build the request payload
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "search_recency_filter": search_recency_filter,
            "stream": stream
        }
        
        # Add max_tokens if provided
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        
        # Set request headers
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        logger.debug(f"Sending query to Perplexity API: {query[:50]}...")
        
        try:
            # Make the API request
            response = self.session.post(
                f"{self.api_base_url}/chat/completions",
                headers=headers,
                json=payload
            )
            
            # Check if the request was successful
            response.raise_for_status()
            
            # Parse the response
            result = response.json()
            logger.debug(f"Received response from Perplexity API: {str(result)[:100]}...")
            
            return result
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error making request to Perplexity API: {str(e)}")
            
            # Try to extract error details if available
            error_message = "Unknown error"
            try:
                error_data = e.response.json() if hasattr(e, 'response') else {}
                error_message = error_data.get('error', {}).get('message', str(e))
            except:
                error_message = str(e)
            
            return {
                "error": error_message,
                "status": "error"
            }
    
    def search(
        self, 
        query: str,
        system_message: Optional[str] = None,
        search_recency_filter: str = "week"
    ) -> Dict[str, Any]:
        """
        Enhanced search through Perplexity with focus on research
        
        Args:
            query: The search query
            system_message: Optional system message to guide the search
            search_recency_filter: Recency filter for results (day, week, month, etc.)
            
        Returns:
            Dict containing the search results with sources
        """
        # Use a research-focused system message if none provided
        if not system_message:
            system_message = "You are a helpful research assistant. Find accurate and recent information, and cite your sources."
        
        return self.ask(
            query=query,
            system_message=system_message,
            model="llama-3.1-sonar-small-128k-online",
            temperature=0.1,  # Lower temperature for more factual responses
            search_recency_filter=search_recency_filter
        )
    
    def summarize(
        self, 
        text: str,
        request_type: str = "summarize",
        output_length: str = "medium"
    ) -> Dict[str, Any]:
        """
        Summarize a piece of text
        
        Args:
            text: The text to summarize
            request_type: Type of summarization (summarize, key_points, etc.)
            output_length: Length of the summary (short, medium, long)
            
        Returns:
            Dict containing the summarized text
        """
        # Define system messages based on request type
        system_messages = {
            "summarize": f"Summarize the following text concisely. Output length: {output_length}.",
            "key_points": f"Extract the key points from the following text. Output length: {output_length}.",
            "simplify": f"Simplify the following text to make it more accessible. Output length: {output_length}."
        }
        
        system_message = system_messages.get(request_type, system_messages["summarize"])
        
        return self.ask(
            query=text,
            system_message=system_message,
            model="llama-3.1-sonar-small-128k-online",
            temperature=0.1  # Lower temperature for more consistent summaries
        )
    
    def extract_data(
        self, 
        text: str, 
        data_format: str = "json",
        schema: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Extract structured data from text
        
        Args:
            text: The text to extract data from
            data_format: Format of the output (json, csv, etc.)
            schema: Optional schema for the data extraction
            
        Returns:
            Dict containing the extracted data
        """
        # Construct system message based on schema
        if schema:
            schema_str = json.dumps(schema, indent=2)
            system_message = f"Extract data from the following text according to this schema: {schema_str}. Return the data in {data_format} format only, with no additional explanations."
        else:
            system_message = f"Extract the key structured data from the following text. Return the data in {data_format} format only, with no additional explanations."
        
        return self.ask(
            query=text,
            system_message=system_message,
            model="llama-3.1-sonar-small-128k-online",
            temperature=0.1  # Lower temperature for more accurate extraction
        )

# Create a singleton instance
perplexity_service = PerplexityService()