"""
ScrollMind.AI - Master Intelligence Assistant UI
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Blueprint, render_template, request, jsonify, session
import json
import uuid
from datetime import datetime

from services.scrollmind_service import scrollmind_service

# Create Blueprint
scrollmind_bp = Blueprint('scrollmind', __name__, url_prefix='/scrollmind')

@scrollmind_bp.route('/')
def index():
    """Render the ScrollMind.AI interface"""
    # Create a new session if needed
    if 'scrollmind_session_id' not in session:
        session_result = scrollmind_service.create_session()
        session['scrollmind_session_id'] = session_result['session_id']
    
    # Get current vertical if any
    session_data = scrollmind_service.get_session(session.get('scrollmind_session_id'))
    current_vertical = session_data['context']['current_vertical'] if session_data else None
    
    return render_template(
        'scrollmind/index.html', 
        title="ScrollMind.AI - Master Intelligence Assistant",
        session_id=session.get('scrollmind_session_id'),
        current_vertical=current_vertical,
        verticals=scrollmind_service.verticals
    )

@scrollmind_bp.route('/api/query', methods=['POST'])
def query():
    """API endpoint to handle queries"""
    data = request.json
    query_text = data.get('query')
    session_id = data.get('session_id')
    
    if not query_text:
        return jsonify({"error": "No query provided"}), 400
    
    if not session_id:
        # Use the session from Flask if available
        session_id = session.get('scrollmind_session_id')
        
        # Create a new session if needed
        if not session_id:
            session_result = scrollmind_service.create_session()
            session_id = session_result['session_id']
            session['scrollmind_session_id'] = session_id
    
    # Process the query
    try:
        response = scrollmind_service.handle_query(session_id, query_text)
        return jsonify(response)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@scrollmind_bp.route('/api/stats')
def stats():
    """API endpoint to get system stats"""
    try:
        stats = scrollmind_service.get_system_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@scrollmind_bp.route('/api/session', methods=['POST'])
def create_session():
    """API endpoint to create a new session"""
    data = request.json
    user_id = data.get('user_id')
    vertical = data.get('vertical')
    
    try:
        session_result = scrollmind_service.create_session(user_id, vertical)
        session['scrollmind_session_id'] = session_result['session_id']
        return jsonify(session_result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@scrollmind_bp.route('/api/session/<session_id>')
def get_session(session_id):
    """API endpoint to get session details"""
    try:
        session_data = scrollmind_service.get_session(session_id)
        if not session_data:
            return jsonify({"error": "Session not found"}), 404
        
        # Remove potentially large conversation history
        if 'conversation_history' in session_data:
            session_data['conversation_count'] = len(session_data['conversation_history'])
            del session_data['conversation_history']
            
        return jsonify(session_data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@scrollmind_bp.route('/terminal')
def terminal():
    """Render the ScrollMind.AI terminal interface"""
    return render_template(
        'scrollmind/terminal.html', 
        title="ScrollMind.AI - Terminal Interface"
    )