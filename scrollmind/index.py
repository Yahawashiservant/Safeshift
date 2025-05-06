"""
ScrollMind.AI - Master Intelligence Assistant UI
"""
import os
import json
import logging
from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from services.scrollmind_service import scrollmind_service

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create blueprint
scrollmind_bp = Blueprint('scrollmind', __name__, url_prefix='/scrollmind')

@scrollmind_bp.route('/')
def index():
    """Render the ScrollMind.AI interface"""
    return render_template('scrollmind/index.html', title="ScrollMind.AI")

@scrollmind_bp.route('/api/query', methods=['POST'])
def query():
    """API endpoint to handle queries"""
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        query_text = data.get('query')
        session_id = data.get('session_id')
        system_message = data.get('system_message')
        
        if not query_text:
            return jsonify({"error": "No query provided"}), 400
        
        result = scrollmind_service.process_query(
            query=query_text,
            session_id=session_id,
            system_message=system_message
        )
        
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        return jsonify({"error": str(e)}), 500

@scrollmind_bp.route('/api/stats', methods=['GET'])
def stats():
    """API endpoint to get system stats"""
    try:
        result = scrollmind_service.get_stats()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        return jsonify({"error": str(e)}), 500

@scrollmind_bp.route('/api/sessions', methods=['POST'])
def create_session():
    """API endpoint to create a new session"""
    try:
        result = scrollmind_service.create_session()
        return jsonify(result)
    except Exception as e:
        logger.error(f"Error creating session: {str(e)}")
        return jsonify({"error": str(e)}), 500

@scrollmind_bp.route('/api/sessions/<session_id>', methods=['GET'])
def get_session(session_id):
    """API endpoint to get session details"""
    try:
        session = scrollmind_service.get_session(session_id)
        if session:
            return jsonify(session)
        else:
            return jsonify({"error": "Session not found"}), 404
    except Exception as e:
        logger.error(f"Error getting session: {str(e)}")
        return jsonify({"error": str(e)}), 500

@scrollmind_bp.route('/terminal')
def terminal():
    """Render the ScrollMind.AI terminal interface"""
    return render_template('scrollmind/terminal.html', title="ScrollMind Terminal")