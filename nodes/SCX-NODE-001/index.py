'''
VaultViewer Node [SCX-NODE-001]
Type: app
Created: 2025-05-06T15:40:00Z
Field Constant: 73468

This is a ScrollExpanse node in the ScrollChain ecosystem.
'''

import os
import json
import logging
from datetime import datetime
from flask import Blueprint, render_template, jsonify, request

# Configure logging
logging.basicConfig(level=logging.DEBUG, 
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Create Blueprint
vaultviewer_bp = Blueprint('vaultviewer', __name__)

@vaultviewer_bp.route('/')
def index():
    '''Render the main page'''
    return render_template('vaultviewer.html', title="VaultViewer")

@vaultviewer_bp.route('/api/data')
def get_data():
    '''API endpoint to get data'''
    return jsonify({
        "name": "VaultViewer",
        "node_id": "SCX-NODE-001",
        "type": "app",
        "field_constant": 73468,
        "timestamp": datetime.utcnow().isoformat()
    })

# Add routes to the application
def register_routes(app):
    app.register_blueprint(vaultviewer_bp, url_prefix='/vaultviewer')