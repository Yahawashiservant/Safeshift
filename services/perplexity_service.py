"""
ScrollChain Perplexity AI Integration
Implements intelligent search and response generation using the Perplexity API
"""
import os
import json
import logging
import requests
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class PerplexityService:
    """Perplexity AI Integration Service"""
    
    def __init__(self):
        """Initialize the Perplexity service"""
        self.api_key = os.environ.get("PERPLEXITY_API_KEY")
        self.base_url = "https://api.perplexity.ai/chat/completions"
        self.default_model = "llama-3.1-sonar-small-128k-online"
        self.logs_dir = os.path.join("logs", "perplexity")
        
        # Ensure directory structure exists
        os.makedirs(self.logs_dir, exist_ok=True)
        
        # Check if API key is available
        if not self.api_key:
            logger.warning("PERPLEXITY_API_KEY environment variable is not set. API calls will fail.")
    
    def ask(self, query, system_message=None, model=None, temperature=0.2, 
           max_tokens=None, search_recency_filter="month", stream=False):
        """
        Send a query to Perplexity API
        
        Args:
            query (str): The user query to process
            system_message (str, optional): System message for context
            model (str, optional): Model to use for processing
            temperature (float, optional): Sampling temperature
            max_tokens (int, optional): Maximum tokens to generate
            search_recency_filter (str, optional): How recent search results should be
            stream (bool, optional): Whether to stream the response
            
        Returns:
            dict: The response from Perplexity API
        """
        if not self.api_key:
            logger.error("Perplexity API key is not set")
            return {
                "error": "API key not configured",
                "message": "Please set the PERPLEXITY_API_KEY environment variable"
            }
        
        # Prepare messages
        messages = []
        if system_message:
            messages.append({
                "role": "system",
                "content": system_message
            })
        
        messages.append({
            "role": "user",
            "content": query
        })
        
        # Prepare request data
        data = {
            "model": model or self.default_model,
            "messages": messages,
            "temperature": temperature,
            "top_p": 0.9,
            "search_domain_filter": ["perplexity.ai"],
            "return_images": False,
            "return_related_questions": False,
            "search_recency_filter": search_recency_filter,
            "top_k": 0,
            "stream": stream,
            "presence_penalty": 0,
            "frequency_penalty": 1
        }
        
        if max_tokens:
            data["max_tokens"] = max_tokens
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        try:
            # Log the request
            self._log_request(query, data)
            
            # Make the API call
            response = requests.post(self.base_url, headers=headers, json=data)
            
            # Check if the request was successful
            if response.status_code == 200:
                result = response.json()
                
                # Log successful response
                self._log_response(query, result)
                
                return result
            else:
                # Log error response
                error_data = {
                    "status_code": response.status_code,
                    "error": response.text
                }
                self._log_error(query, error_data)
                
                return {
                    "error": f"API request failed with status {response.status_code}",
                    "details": response.text
                }
                
        except Exception as e:
            error_info = {
                "error": str(e),
                "type": type(e).__name__
            }
            self._log_error(query, error_info)
            
            return {
                "error": "Exception during API call",
                "message": str(e)
            }
    
    def get_agent_response(self, agent_name, query, context=None, attributes=None):
        """
        Get a response from a Perplexity agent with specific characteristics
        
        Args:
            agent_name (str): Name of the agent
            query (str): The query to process
            context (str, optional): Additional context
            attributes (dict, optional): Attributes to customize agent behavior
            
        Returns:
            dict: Response information including the agent's answer
        """
        # Set default attributes if none provided
        if attributes is None:
            attributes = {}
        
        # Get agent system message based on agent name
        system_message = self._get_agent_system_message(agent_name, attributes)
        
        # Combine query with context if provided
        full_query = query
        if context:
            full_query = f"{context}\n\n{query}"
        
        # Set model based on agent complexity
        model = attributes.get("model", self.default_model)
        temperature = attributes.get("temperature", 0.2)
        
        # Get response from Perplexity
        response = self.ask(
            full_query, 
            system_message=system_message,
            model=model,
            temperature=temperature
        )
        
        # Format and return the result
        if "error" in response:
            return {
                "agent": agent_name,
                "query": query,
                "success": False,
                "error": response.get("error"),
                "message": response.get("message", "Unknown error")
            }
        
        # Extract the content from the response
        content = ""
        citations = []
        
        if "choices" in response and len(response["choices"]) > 0:
            content = response["choices"][0]["message"]["content"]
        
        if "citations" in response:
            citations = response["citations"]
        
        return {
            "agent": agent_name,
            "query": query,
            "success": True,
            "content": content,
            "citations": citations,
            "timestamp": datetime.utcnow().isoformat(),
            "agent_attributes": attributes
        }
    
    def analyze_document(self, document_text, analysis_type="summary", attributes=None):
        """
        Analyze a document using Perplexity AI
        
        Args:
            document_text (str): The document text to analyze
            analysis_type (str): Type of analysis to perform (summary, sentiment, extraction, etc.)
            attributes (dict, optional): Additional analysis attributes
            
        Returns:
            dict: Analysis results
        """
        # Set default attributes if none provided
        if attributes is None:
            attributes = {}
        
        # Determine system message based on analysis type
        system_message = "Analyze the following document and provide detailed insights."
        
        if analysis_type == "summary":
            system_message = "Provide a concise summary of the following document, highlighting key points and insights."
        elif analysis_type == "sentiment":
            system_message = "Analyze the sentiment of the following document, identifying positive, negative, or neutral tone."
        elif analysis_type == "extraction":
            system_message = "Extract key information from the following document, including dates, names, organizations, and important facts."
        
        # Customize system message if provided in attributes
        if "system_message" in attributes:
            system_message = attributes["system_message"]
        
        # Construct query based on analysis type
        query = f"Analysis type: {analysis_type}\n\nDocument text:\n{document_text}"
        
        # Get response from Perplexity
        response = self.ask(
            query,
            system_message=system_message,
            model=attributes.get("model", self.default_model),
            temperature=attributes.get("temperature", 0.2)
        )
        
        # Format and return the result
        if "error" in response:
            return {
                "analysis_type": analysis_type,
                "success": False,
                "error": response.get("error"),
                "message": response.get("message", "Unknown error")
            }
        
        # Extract the content from the response
        content = ""
        citations = []
        
        if "choices" in response and len(response["choices"]) > 0:
            content = response["choices"][0]["message"]["content"]
        
        if "citations" in response:
            citations = response["citations"]
        
        return {
            "analysis_type": analysis_type,
            "success": True,
            "result": content,
            "citations": citations,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def search_domain_info(self, query, domain, attributes=None):
        """
        Search for information related to a specific domain
        
        Args:
            query (str): The search query
            domain (str): The domain to focus on (e.g., "solar", "construction", "health")
            attributes (dict, optional): Additional search attributes
            
        Returns:
            dict: Search results
        """
        # Set default attributes if none provided
        if attributes is None:
            attributes = {}
        
        # Create system message for domain-specific search
        system_message = f"You are an expert in {domain}. Provide accurate and detailed information about {domain} topics."
        
        # Customize system message if provided in attributes
        if "system_message" in attributes:
            system_message = attributes["system_message"]
        
        # Get response from Perplexity
        response = self.ask(
            query,
            system_message=system_message,
            model=attributes.get("model", self.default_model),
            temperature=attributes.get("temperature", 0.2),
            search_recency_filter=attributes.get("search_recency_filter", "month")
        )
        
        # Format and return the result
        if "error" in response:
            return {
                "domain": domain,
                "query": query,
                "success": False,
                "error": response.get("error"),
                "message": response.get("message", "Unknown error")
            }
        
        # Extract the content from the response
        content = ""
        citations = []
        
        if "choices" in response and len(response["choices"]) > 0:
            content = response["choices"][0]["message"]["content"]
        
        if "citations" in response:
            citations = response["citations"]
        
        return {
            "domain": domain,
            "query": query,
            "success": True,
            "result": content,
            "citations": citations,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def generate_market_report(self, vertical, timeframe="current", focus=None, attributes=None):
        """
        Generate a market report for a specific vertical
        
        Args:
            vertical (str): The vertical to analyze (e.g., "solar", "construction", "health")
            timeframe (str): The timeframe to focus on (e.g., "current", "1y", "5y")
            focus (str, optional): Specific focus area within the vertical
            attributes (dict, optional): Additional report attributes
            
        Returns:
            dict: Market report data
        """
        # Set default attributes if none provided
        if attributes is None:
            attributes = {}
        
        # Create system message for market report
        system_message = f"You are a market analyst specializing in the {vertical} industry. Provide a detailed market report with data-driven insights."
        
        # Customize system message if provided in attributes
        if "system_message" in attributes:
            system_message = attributes["system_message"]
        
        # Construct query for market report
        query = f"Generate a comprehensive market report for the {vertical} industry"
        
        if focus:
            query += f" with a focus on {focus}"
        
        query += f" for the {timeframe} timeframe. Include market trends, key players, opportunities, challenges, and future outlook."
        
        # Get response from Perplexity
        response = self.ask(
            query,
            system_message=system_message,
            model=attributes.get("model", self.default_model),
            temperature=attributes.get("temperature", 0.2),
            search_recency_filter=attributes.get("search_recency_filter", "month")
        )
        
        # Format and return the result
        if "error" in response:
            return {
                "vertical": vertical,
                "timeframe": timeframe,
                "focus": focus,
                "success": False,
                "error": response.get("error"),
                "message": response.get("message", "Unknown error")
            }
        
        # Extract the content from the response
        content = ""
        citations = []
        
        if "choices" in response and len(response["choices"]) > 0:
            content = response["choices"][0]["message"]["content"]
        
        if "citations" in response:
            citations = response["citations"]
        
        # Parse the content to extract structured report sections
        report_sections = self._parse_report_sections(content)
        
        return {
            "vertical": vertical,
            "timeframe": timeframe,
            "focus": focus,
            "success": True,
            "report": {
                "full_text": content,
                "sections": report_sections
            },
            "citations": citations,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _get_agent_system_message(self, agent_name, attributes=None):
        """
        Get the system message for a specific agent
        
        Args:
            agent_name (str): Name of the agent
            attributes (dict, optional): Agent attributes
            
        Returns:
            str: System message for the agent
        """
        if attributes and "system_message" in attributes:
            return attributes["system_message"]
        
        # Default agent system messages
        agent_messages = {
            "BitForceBot": "You are BitForceBot, an AI assistant specializing in lead generation and user interaction for business applications. Provide concise, accurate, and helpful responses.",
            
            "ScrollYieldAgent": "You are ScrollYieldAgent, a financial analysis expert specializing in yield calculation, market forecasting, and economic modeling. Provide data-driven insights and clear financial analysis.",
            
            "HealerBot": "You are HealerBot, a specialized AI designed to diagnose and repair issues in systems, applications, and data. Provide focused troubleshooting and actionable solutions.",
            
            "TokenScribe": "You are TokenScribe, an expert in tokenomics, blockchain systems, and digital asset management. Provide detailed analysis of token mechanisms, market forces, and blockchain applications.",
            
            "ShapeBot": "You are ShapeBot, a specialist in market dynamics, economic patterns, and business intelligence. Analyze trends, identify opportunities, and provide strategic recommendations."
        }
        
        # Return default message if agent not found
        return agent_messages.get(agent_name, "You are an AI assistant. Provide accurate and helpful responses.")
    
    def _parse_report_sections(self, report_text):
        """
        Parse report text into structured sections
        
        Args:
            report_text (str): The full report text
            
        Returns:
            dict: Structured report sections
        """
        # Simple section parser based on headers
        sections = {}
        current_section = "overview"
        current_content = []
        
        for line in report_text.split('\n'):
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
            
            # Check if line is a header
            if line.startswith('#') or line.isupper() or (len(line) < 50 and line.endswith(':')):
                # Save previous section if it has content
                if current_content:
                    sections[current_section] = '\n'.join(current_content)
                    current_content = []
                
                # Extract new section name
                section_name = line.lower().replace('#', '').replace(':', '').strip()
                current_section = section_name
            else:
                current_content.append(line)
        
        # Save the last section
        if current_content:
            sections[current_section] = '\n'.join(current_content)
        
        return sections
    
    def _log_request(self, query, data):
        """Log API request details"""
        log_file = os.path.join(self.logs_dir, "requests.json")
        
        try:
            # Read existing logs if file exists
            logs = []
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    logs = json.load(f)
            
            # Add new log entry
            log_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "query": query,
                "request_data": {
                    "model": data["model"],
                    "messages": data["messages"],
                    "temperature": data["temperature"]
                }
            }
            
            logs.append(log_entry)
            
            # Keep only the last 100 logs
            if len(logs) > 100:
                logs = logs[-100:]
            
            # Save logs
            with open(log_file, 'w') as f:
                json.dump(logs, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error logging request: {str(e)}")
    
    def _log_response(self, query, response):
        """Log successful API response"""
        log_file = os.path.join(self.logs_dir, "responses.json")
        
        try:
            # Read existing logs if file exists
            logs = []
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    logs = json.load(f)
            
            # Extract relevant info from response
            content = ""
            if "choices" in response and len(response["choices"]) > 0:
                content = response["choices"][0]["message"]["content"]
            
            # Add new log entry
            log_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "query": query,
                "model": response.get("model", "unknown"),
                "content": content[:500] + ("..." if len(content) > 500 else ""),  # Truncate long responses
                "tokens": response.get("usage", {})
            }
            
            logs.append(log_entry)
            
            # Keep only the last 100 logs
            if len(logs) > 100:
                logs = logs[-100:]
            
            # Save logs
            with open(log_file, 'w') as f:
                json.dump(logs, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error logging response: {str(e)}")
    
    def _log_error(self, query, error_data):
        """Log API error"""
        log_file = os.path.join(self.logs_dir, "errors.json")
        
        try:
            # Read existing logs if file exists
            logs = []
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    logs = json.load(f)
            
            # Add new log entry
            log_entry = {
                "timestamp": datetime.utcnow().isoformat(),
                "query": query,
                "error": error_data
            }
            
            logs.append(log_entry)
            
            # Keep only the last 100 logs
            if len(logs) > 100:
                logs = logs[-100:]
            
            # Save logs
            with open(log_file, 'w') as f:
                json.dump(logs, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error logging API error: {str(e)}")