"""
Restore full functionality after migration is applied
This script uncomments the description and timestamp fields in the models
"""
import re

def restore_model_fields():
    """Restore the commented out fields in the models"""
    
    # File paths
    models_file = "app/v1/features/feedbacks/models.py"
    service_file = "app/v1/features/feedbacks/service.py"
    
    print("🔄 Restoring full functionality after migration...")
    
    # Restore models.py
    with open(models_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Restore description fields
    content = re.sub(
        r'# description: Optional\[str\] = Field\(default=None, max_length=255\)  # Temporarily commented out until migration',
        'description: Optional[str] = Field(default=None, max_length=255)',
        content
    )
    
    # Restore timestamp fields
    content = re.sub(
        r'# created_at: datetime = Field\(default_factory=datetime\.utcnow\)  # Temporarily commented out until migration',
        'created_at: datetime = Field(default_factory=datetime.utcnow)',
        content
    )
    
    content = re.sub(
        r'# updated_at: datetime = Field\(default_factory=datetime\.utcnow\)  # Temporarily commented out until migration',
        'updated_at: datetime = Field(default_factory=datetime.utcnow)',
        content
    )
    
    with open(models_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Restored model fields")
    
    # Restore service.py
    with open(service_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Restore updated_at assignments
    content = re.sub(
        r'# category\.updated_at = datetime\.utcnow\(\)  # Temporarily commented out until migration',
        'category.updated_at = datetime.utcnow()',
        content
    )
    
    content = re.sub(
        r'# feedback\.updated_at = datetime\.utcnow\(\)  # Temporarily commented out until migration',
        'feedback.updated_at = datetime.utcnow()',
        content
    )
    
    with open(service_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ Restored service functionality")
    print("🎉 Full functionality restored! You can now use description fields and timestamps.")

if __name__ == "__main__":
    restore_model_fields()

