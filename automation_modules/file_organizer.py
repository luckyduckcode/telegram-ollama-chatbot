"""
File Organization Automation Module
Organizes files in directories based on type, date, or custom rules
"""

import os
import shutil
from datetime import datetime
import mimetypes
import sys

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from orchestrator.orchestrator import AutomationModule

class FileOrganizerAutomation(AutomationModule):
    def __init__(self):
        super().__init__()
        self.name = "File Organizer"
        self.description = "Automatically organize files by type, date, or custom rules"
        self.parameters = {
            'source_path': {'type': 'string', 'required': True, 'description': 'Source directory to organize'},
            'organization_type': {'type': 'string', 'default': 'type', 'options': ['type', 'date', 'size']},
            'create_folders': {'type': 'boolean', 'default': True},
            'file_types': {'type': 'array', 'default': ['documents', 'images', 'videos', 'audio', 'archives']}
        }
    
    def execute(self, parameters=None):
        """Execute file organization"""
        if not parameters:
            parameters = {}
        
        source_path = parameters.get('source_path', os.path.expanduser('~/Downloads'))
        organization_type = parameters.get('organization_type', 'type')
        create_folders = parameters.get('create_folders', True)
        
        self.log(f"Starting file organization in: {source_path}")
        
        if not os.path.exists(source_path):
            raise Exception(f"Source path does not exist: {source_path}")
        
        organized_files = []
        
        try:
            if organization_type == 'type':
                organized_files = self._organize_by_type(source_path, create_folders)
            elif organization_type == 'date':
                organized_files = self._organize_by_date(source_path, create_folders)
            elif organization_type == 'size':
                organized_files = self._organize_by_size(source_path, create_folders)
            
            self.log(f"Successfully organized {len(organized_files)} files")
            
            return {
                'success': True,
                'files_organized': len(organized_files),
                'files': organized_files,
                'organization_type': organization_type,
                'source_path': source_path
            }
            
        except Exception as e:
            self.log(f"Error during organization: {str(e)}")
            raise
    
    def _organize_by_type(self, source_path, create_folders):
        """Organize files by file type"""
        organized_files = []
        
        file_type_mapping = {
            'documents': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx'],
            'images': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.ico', '.webp'],
            'videos': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv', '.webm', '.m4v'],
            'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma', '.m4a'],
            'archives': ['.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz'],
            'code': ['.py', '.js', '.html', '.css', '.cpp', '.java', '.c', '.h'],
            'executables': ['.exe', '.msi', '.app', '.deb', '.rpm', '.dmg']
        }
        
        for filename in os.listdir(source_path):
            file_path = os.path.join(source_path, filename)
            
            if os.path.isfile(file_path):
                file_ext = os.path.splitext(filename)[1].lower()
                
                # Determine file category
                category = 'other'
                for cat, extensions in file_type_mapping.items():
                    if file_ext in extensions:
                        category = cat
                        break
                
                # Create destination folder
                dest_folder = os.path.join(source_path, category.capitalize())
                if create_folders and not os.path.exists(dest_folder):
                    os.makedirs(dest_folder)
                    self.log(f"Created folder: {dest_folder}")
                
                # Move file
                dest_path = os.path.join(dest_folder, filename)
                if not os.path.exists(dest_path):
                    shutil.move(file_path, dest_path)
                    organized_files.append({
                        'filename': filename,
                        'from': file_path,
                        'to': dest_path,
                        'category': category
                    })
                    self.log(f"Moved {filename} to {category}")
        
        return organized_files
    
    def _organize_by_date(self, source_path, create_folders):
        """Organize files by modification date"""
        organized_files = []
        
        for filename in os.listdir(source_path):
            file_path = os.path.join(source_path, filename)
            
            if os.path.isfile(file_path):
                # Get file modification time
                mod_time = os.path.getmtime(file_path)
                date_folder = datetime.fromtimestamp(mod_time).strftime('%Y-%m')
                
                # Create destination folder
                dest_folder = os.path.join(source_path, date_folder)
                if create_folders and not os.path.exists(dest_folder):
                    os.makedirs(dest_folder)
                    self.log(f"Created date folder: {dest_folder}")
                
                # Move file
                dest_path = os.path.join(dest_folder, filename)
                if not os.path.exists(dest_path):
                    shutil.move(file_path, dest_path)
                    organized_files.append({
                        'filename': filename,
                        'from': file_path,
                        'to': dest_path,
                        'date': date_folder
                    })
                    self.log(f"Moved {filename} to {date_folder}")
        
        return organized_files
    
    def _organize_by_size(self, source_path, create_folders):
        """Organize files by size"""
        organized_files = []
        
        for filename in os.listdir(source_path):
            file_path = os.path.join(source_path, filename)
            
            if os.path.isfile(file_path):
                file_size = os.path.getsize(file_path)
                
                # Determine size category
                if file_size < 1024 * 1024:  # < 1MB
                    size_category = 'small'
                elif file_size < 100 * 1024 * 1024:  # < 100MB
                    size_category = 'medium'
                else:  # >= 100MB
                    size_category = 'large'
                
                # Create destination folder
                dest_folder = os.path.join(source_path, f'{size_category}_files')
                if create_folders and not os.path.exists(dest_folder):
                    os.makedirs(dest_folder)
                    self.log(f"Created size folder: {dest_folder}")
                
                # Move file
                dest_path = os.path.join(dest_folder, filename)
                if not os.path.exists(dest_path):
                    shutil.move(file_path, dest_path)
                    organized_files.append({
                        'filename': filename,
                        'from': file_path,
                        'to': dest_path,
                        'size_category': size_category,
                        'size_bytes': file_size
                    })
                    self.log(f"Moved {filename} to {size_category}_files")
        
        return organized_files