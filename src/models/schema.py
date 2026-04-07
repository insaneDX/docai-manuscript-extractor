from typing import Dict, List, Optional
from dataclasses import dataclass, asdict

@dataclass
class ManuscriptMetadata:
    manuscript_id: str
    
    # Author Identification
    authors: List[str]
    corresponding_authors: List[Dict[str, str]] # [{"name": "", "email": ""}]

    # Author Metadata
    countries: List[str]
    affiliations: List[str]

    # Content Analysis
    table_citations_count: int
    table_citations_list: List[str]
    conflict_of_interest: Optional[str]
    institutions: List[str]

    def to_dict(self):
        return asdict(self)
