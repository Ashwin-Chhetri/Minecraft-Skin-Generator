"""
Data contracts for PaintPlan v2.

Defines structured data types for the UV Layout Planner output.
"""

from dataclasses import dataclass, field, asdict
from typing import Dict, List, Any, Optional
import json


@dataclass
class PaintOp:
    """Represents a single paint operation."""
    op: str
    params: Dict[str, Any] = field(default_factory=dict)
    
    def to_list(self) -> List[Any]:
        """Convert to list format [op, params] or [op, style, k=v...]."""
        if self.params:
            return [self.op, self.params]
        return [self.op]
    
    @classmethod
    def from_list(cls, op_list: List[Any]) -> 'PaintOp':
        """Create PaintOp from list format."""
        if len(op_list) == 0:
            raise ValueError("Empty operation list")
        
        op = op_list[0]
        if len(op_list) == 1:
            return cls(op=op)
        elif len(op_list) == 2 and isinstance(op_list[1], dict):
            return cls(op=op, params=op_list[1])
        else:
            # Handle legacy format [op, style, k=v...]
            params = {}
            if len(op_list) > 1:
                params['style'] = op_list[1]
            for item in op_list[2:]:
                if isinstance(item, str) and '=' in item:
                    key, value = item.split('=', 1)
                    params[key] = value
            return cls(op=op, params=params)


@dataclass
class Assignment:
    """Assignment of paint operations to a specific UV part."""
    id: str
    part: str
    uv_region: Dict[str, int]
    ops: List[PaintOp] = field(default_factory=list)
    z_index: int = 0
    symmetry: Optional[Dict] = None
    notes: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-friendly dictionary."""
        return {
            "id": self.id,
            "part": self.part,
            "uv_region": self.uv_region.copy(),
            "ops": [op.to_list() for op in self.ops],
            "z_index": self.z_index,
            "symmetry": self.symmetry,
            "notes": self.notes
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Assignment':
        """Create Assignment from dictionary."""
        ops = [PaintOp.from_list(op_data) for op_data in data.get('ops', [])]
        return cls(
            id=data['id'],
            part=data['part'],
            uv_region=data['uv_region'],
            ops=ops,
            z_index=data.get('z_index', 0),
            symmetry=data.get('symmetry'),
            notes=data.get('notes', '')
        )


@dataclass
class PaintPlan:
    """Complete paint plan for UV layout."""
    version: str
    model: str
    constraints: Dict[str, Any]
    assignments: List[Assignment]
    debug: Dict[str, Any] = field(default_factory=dict)
    seed: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-friendly dictionary."""
        return {
            "version": self.version,
            "model": self.model,
            "constraints": self.constraints.copy(),
            "assignments": [assignment.to_dict() for assignment in self.assignments],
            "debug": self.debug.copy(),
            "seed": self.seed,
            "metadata": {
                "archetype": self.debug.get("archetype", "unknown"),
                "uv_template": "minecraft_64x64",
                "assignments_count": len(self.assignments)
            }
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PaintPlan':
        """Create PaintPlan from dictionary."""
        assignments = [Assignment.from_dict(assignment_data) 
                      for assignment_data in data.get('assignments', [])]
        return cls(
            version=data.get('version', '2.0'),
            model=data['model'],
            constraints=data.get('constraints', {}),
            assignments=assignments,
            debug=data.get('debug', {}),
            seed=data.get('seed', 0)
        )
    
    def validate(self) -> List[str]:
        """
        Validate the paint plan structure.
        
        Returns:
            List of validation errors (empty if valid)
        """
        errors = []
        
        # Validate basic structure
        if not self.model:
            errors.append("Missing model")
        if not self.assignments:
            errors.append("No assignments found")
            
        # Validate assignments
        for i, assignment in enumerate(self.assignments):
            if not assignment.part:
                errors.append(f"Assignment {i}: Missing part")
            if not assignment.uv_region:
                errors.append(f"Assignment {i}: Missing uv_region")
            else:
                # Validate UV coordinates
                uv = assignment.uv_region
                required_keys = ['x', 'y', 'width', 'height']
                if not all(key in uv for key in required_keys):
                    errors.append(f"Assignment {i}: Invalid uv_region keys")
                else:
                    x, y, w, h = uv['x'], uv['y'], uv['width'], uv['height']
                    if x < 0 or y < 0 or w <= 0 or h <= 0:
                        errors.append(f"Assignment {i}: Invalid uv_region values")
                    if x + w > 64 or y + h > 64:
                        errors.append(f"Assignment {i}: UV region exceeds 64x64 bounds")
            
            if not assignment.ops:
                errors.append(f"Assignment {i}: No operations specified")
                
        return errors
    
    def sort_by_z_index(self):
        """Sort assignments by z_index (base layers first)."""
        self.assignments.sort(key=lambda a: a.z_index)
