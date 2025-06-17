import json
import os
from pathlib import Path
from typing import List, Optional
from shared_models import Profile


class ProfileManager:
    def __init__(self, profiles_dir: str = "assets/profiles"):
        self.profiles_dir = Path(profiles_dir)
        if not self.profiles_dir.exists():
            raise ValueError(f"Profiles directory {profiles_dir} does not exist")
    
    def load_profile(self, profile_id: str) -> Optional[Profile]:
        """Load a profile by ID from JSON file."""
        profile_files = list(self.profiles_dir.glob("*.json"))
        
        for profile_file in profile_files:
            try:
                with open(profile_file, 'r', encoding='utf-8') as f:
                    profile_data = json.load(f)
                
                if profile_data.get('id') == profile_id:
                    return Profile(**profile_data)
            except (json.JSONDecodeError, ValueError) as e:
                print(f"Error loading profile from {profile_file}: {e}")
                continue
        
        return None
    
    def list_profiles(self) -> List[Profile]:
        """List all available profiles."""
        profiles = []
        profile_files = list(self.profiles_dir.glob("*.json"))
        
        for profile_file in profile_files:
            try:
                with open(profile_file, 'r', encoding='utf-8') as f:
                    profile_data = json.load(f)
                
                profile = Profile(**profile_data)
                profiles.append(profile)
            except (json.JSONDecodeError, ValueError) as e:
                print(f"Error loading profile from {profile_file}: {e}")
                continue
        
        return profiles
    
    def get_profile_ids(self) -> List[str]:
        """Get list of all profile IDs."""
        profiles = self.list_profiles()
        return [profile.id for profile in profiles]