import anthropic
import base64
import json
import os
from typing import Dict, Any, Tuple
from PIL import Image
import io


class ClaudeVisionService:
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)

    def _classify_photo_type(self, image_data: bytes, media_type: str) -> str:
        """
        Classify the type of construction photo.
        Returns: 'roof_damage', 'material_delivery', or 'general_construction'
        """
        image_base64 = base64.standard_b64encode(image_data).decode("utf-8")

        classification_prompt = """Classify this construction photo into ONE of these categories:

CRITICAL CLASSIFICATION RULES:

1. "roof_damage" - Choose this if you can see ANY of these:
   - Close-up view of shingles, roofing material, or roof surface
   - Asphalt shingles (3-tab or architectural) filling most of the frame
   - Photo taken ON a roof looking down at shingles
   - Roof texture, shingle patterns, or roofing details are visible
   - Even if the photo shows the EDGE of a roof with some sky/background
   - If you can clearly see individual shingles or roofing material texture

2. "material_delivery" - Choose this if:
   - The PRIMARY subject is construction materials ON THE GROUND
   - Large piles of gravel, sand, aggregate, stone
   - Stacks of lumber, plywood sheets on ground/pallets
   - Materials in trucks or staging areas at ground level
   - DO NOT choose this if you see roofing shingles installed on a structure

3. "general_construction" - ONLY choose this if:
   - Wide construction site view
   - Building exterior/framing (not focused on roof)
   - Other construction activities not fitting above categories

KEY DISTINCTIONS:
- Installed shingles on a roof = "roof_damage" (even if no obvious damage)
- Materials on ground/pallets = "material_delivery"
- When in doubt between roof_damage and general_construction, choose "roof_damage" if you can see shingle texture

Return ONLY a JSON object:
{
  "photo_type": "roof_damage" or "material_delivery" or "general_construction",
  "confidence": 0.0-1.0,
  "reasoning": "what made you choose this category"
}"""

        message = self.client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": image_base64,
                            },
                        },
                        {
                            "type": "text",
                            "text": classification_prompt
                        }
                    ],
                }
            ],
        )

        response_text = message.content[0].text

        # Extract JSON from response
        if "```json" in response_text:
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()
        elif "```" in response_text:
            json_start = response_text.find("```") + 3
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()

        classification = json.loads(response_text)
        return classification["photo_type"]

    def _get_image_dimensions(self, image_data: bytes) -> Tuple[int, int]:
        """Get image dimensions from image bytes."""
        image = Image.open(io.BytesIO(image_data))
        return image.size

    def _segment_image_into_grid(self, image_data: bytes) -> Dict[str, bytes]:
        """
        Segment an image into a 2x2 grid and return each cell as separate image bytes.
        Returns a dict with keys like "1,1", "1,2", etc. mapping to image bytes.
        """
        image = Image.open(io.BytesIO(image_data))
        width, height = image.size

        # Calculate cell dimensions
        cell_width = width // 2
        cell_height = height // 2

        grid_cells = {}

        for row in range(1, 3):
            for col in range(1, 3):
                # Calculate crop coordinates
                left = (col - 1) * cell_width
                top = (row - 1) * cell_height
                right = col * cell_width if col < 2 else width
                bottom = row * cell_height if row < 2 else height

                # Crop the cell
                cell_image = image.crop((left, top, right, bottom))

                # Convert to bytes
                buffer = io.BytesIO()
                cell_image.save(buffer, format='PNG')
                cell_bytes = buffer.getvalue()

                grid_cells[f"{row},{col}"] = cell_bytes

        return grid_cells

    def _grid_to_bounding_box(self, row: int, col: int) -> Dict[str, float]:
        """
        Convert grid coordinates (1-2, 1-2) to bounding box percentages.
        Grid is 2x2, so each cell is 50% wide and tall.
        """
        # Each cell is 50% of the image
        cell_width = 50.0
        cell_height = 50.0

        # Convert to 0-indexed for calculation
        x = (col - 1) * cell_width
        y = (row - 1) * cell_height

        return {
            "x": round(x, 1),
            "y": round(y, 1),
            "width": round(cell_width, 1),
            "height": round(cell_height, 1)
        }

    def _create_grid_cell_damage_prompt(self) -> str:
        """Create a simple prompt for analyzing a single grid cell for damage."""
        return """Analyze this section of a roof for damage.

This is ONE cell from a 2x2 grid of a larger roof photo. Focus ONLY on what you see in this specific image section.

Look for:
- Hail damage (dents, bruising, pitting on shingles)
- Wind damage (lifted or blown-off shingles)
- Missing shingles
- Cracked or broken shingles
- Damaged flashing

Return a JSON object with this structure:
{
  "has_damage": true or false,
  "damage_type": "string (hail_damage, wind_damage, missing_shingles, cracked_shingles) or null if no damage",
  "severity": "string (minor, moderate, severe) or null if no damage",
  "confidence": 0.0-1.0,
  "description": "detailed description of damage visible in this section, or 'No visible damage' if clean"
}

Be conservative - only report damage if you clearly see it in THIS section. If the section looks normal/undamaged, set has_damage to false."""

    def _create_roof_damage_prompt(self) -> str:
        """Create the prompt for analyzing roof damage."""
        return """You are an expert at analyzing roof damage in construction photos.

Analyze this roof photo ONLY for damage. DO NOT count materials or construction supplies.

IMPORTANT GUIDELINES:
- DO NOT report loose granules, gravel, or debris on the roof as "materials" - these are signs of damage, not deliveries
- If damage (like hail damage) is widespread across the entire roof, create separate detection entries for EACH grid cell that shows damage
- For widespread damage, you should report multiple detections across different grid cells
- Each grid cell with visible damage should get its own detection entry

Look for:
- Hail damage (dents, bruising, pitting on shingles - often widespread across entire roof)
- Wind damage (lifted or blown-off shingles)
- Missing shingles
- Cracked or broken shingles
- Damaged flashing or roof penetrations

CRITICAL - GRID SYSTEM: Divide the image into a 3x3 grid. Think of row as vertical position (top to bottom) and col as horizontal position (left to right):

ROW VALUES (vertical position from TOP to BOTTOM):
- row: 1 = TOP third of the image
- row: 2 = MIDDLE third of the image
- row: 3 = BOTTOM third of the image

COLUMN VALUES (horizontal position from LEFT to RIGHT):
- col: 1 = LEFT third of the image
- col: 2 = CENTER third of the image
- col: 3 = RIGHT third of the image

GRID POSITIONS:
- (1,1) = top-left    | (1,2) = top-center    | (1,3) = top-right
- (2,1) = middle-left | (2,2) = CENTER        | (2,3) = middle-right
- (3,1) = bottom-left | (3,2) = bottom-center | (3,3) = bottom-right

Return your analysis as a JSON object with this exact structure:
{
  "detections": [
    {
      "damage_type": "string (e.g., hail_damage, wind_damage, missing_shingles, cracked_shingles)",
      "severity": "string (minor, moderate, or severe)",
      "grid_location": {"row": 1-3, "col": 1-3},
      "confidence": 0.0-1.0,
      "description": "detailed description of the damage in this specific grid cell"
    }
  ],
  "materials": [],
  "summary": "brief overall summary of roof damage findings across the entire roof"
}

IMPORTANT:
- If hail damage or other damage is present across the ENTIRE roof, create a separate detection entry for EACH affected grid cell
- Do NOT create a single detection for widespread damage - split it by grid cell
- If you don't see any damage, return an empty array for detections
- ALWAYS leave materials as an empty array - NEVER report materials on a roof damage photo"""

    def _create_material_delivery_prompt(self) -> str:
        """Create the prompt for analyzing material deliveries."""
        return """You are an expert at identifying, counting, and estimating volumes of construction materials in delivery photos.

Analyze this photo ONLY for construction materials in the FOREGROUND. DO NOT analyze buildings, roofs, or structures in the background. DO NOT look for damage.

IGNORE background elements like:
- Houses, buildings, fences in the background
- Any roofs or structures
- Landscaping or vegetation

FOCUS ONLY ON foreground materials like:
- Gravel piles (aggregate, stone)
- Sand piles
- Dirt/soil piles
- Lumber stacks
- Plywood sheets
- Roofing material bundles

VOLUME ESTIMATION FOR PILES (gravel, sand, dirt):
For pile materials, estimate the approximate volume in cubic yards:
- Small pile (car-sized): ~2-5 cubic yards
- Medium pile (small truck bed): ~5-10 cubic yards
- Large pile (dump truck load): ~10-20 cubic yards
- Very large pile (multiple truck loads): ~20+ cubic yards

Consider the pile's:
- Approximate height (how tall does it look?)
- Base diameter/footprint (how wide?)
- Shape (conical, irregular heap)
- Visual reference objects (vehicles, people, buildings for scale)

IMPORTANT - For large piles that span multiple grid cells:
- If a material pile covers multiple grid cells, create ONE entry that lists ALL cells it covers
- Use grid_locations array to specify ALL cells the material occupies
- Also set grid_location to the PRIMARY/CENTER cell (for reference)
- Example: A large pile covering bottom-left AND bottom-right would have:
  - grid_location: {"row": 2, "col": 1} (primary cell)
  - grid_locations: [{"row": 2, "col": 1}, {"row": 2, "col": 2}] (all cells)

CRITICAL - GRID SYSTEM: Divide the image into a 2x2 grid:

ROW VALUES (vertical position from TOP to BOTTOM):
- row: 1 = TOP half of the image
- row: 2 = BOTTOM half of the image

COLUMN VALUES (horizontal position from LEFT to RIGHT):
- col: 1 = LEFT half of the image
- col: 2 = RIGHT half of the image

GRID POSITIONS:
- (1,1) = top-left    | (1,2) = top-right
- (2,1) = bottom-left | (2,2) = bottom-right

Return your analysis as a JSON object with this exact structure:
{
  "detections": [],
  "materials": [
    {
      "material_type": "string (e.g., gravel, sand, dirt, lumber, plywood_sheets)",
      "quantity": number,
      "unit": "string (piles, cubic_yards, pieces, sheets, bundles, etc)",
      "estimated_volume_cubic_yards": number or null (for piles only, null for countable items),
      "grid_location": {"row": 1-2, "col": 1-2},
      "grid_locations": [{"row": 1-2, "col": 1-2}, ...] or null (list ALL cells if material spans multiple, null if only one cell)
    }
  ],
  "summary": "brief overall summary of materials visible in foreground with volume estimates (ignore background buildings/structures)"
}

IMPORTANT:
- For pile materials (gravel, sand, dirt): use unit "piles" AND provide estimated_volume_cubic_yards
- For materials spanning MULTIPLE cells: include grid_locations array with ALL cells covered
- For materials in SINGLE cell: set grid_locations to null or omit it
- For countable items (lumber, sheets): use appropriate unit (pieces, sheets) and set estimated_volume_cubic_yards to null
- If you don't see any materials in the foreground, return an empty array for materials
- DO NOT analyze damage or background structures - leave detections as an empty array"""

    def _create_general_construction_prompt(self) -> str:
        """Create the prompt for general construction analysis."""
        return """You are an expert at analyzing construction site photos.

Analyze this image for:
1. Roof damage (hail damage, wind damage, missing shingles, cracked shingles, etc.)
2. Material counting (asphalt shingles, plywood sheets, gravel, etc.)

CRITICAL - GRID SYSTEM: Divide the image into a 3x3 grid. Think of row as vertical position (top to bottom) and col as horizontal position (left to right):

ROW VALUES (vertical position from TOP to BOTTOM):
- row: 1 = TOP third of the image
- row: 2 = MIDDLE third of the image
- row: 3 = BOTTOM third of the image

COLUMN VALUES (horizontal position from LEFT to RIGHT):
- col: 1 = LEFT third of the image
- col: 2 = CENTER third of the image
- col: 3 = RIGHT third of the image

GRID POSITIONS:
- (1,1) = top-left    | (1,2) = top-center    | (1,3) = top-right
- (2,1) = middle-left | (2,2) = CENTER        | (2,3) = middle-right
- (3,1) = bottom-left | (3,2) = bottom-center | (3,3) = bottom-right

For each damage or material you identify, carefully determine which grid cell it's primarily located in by checking:
1. Is it in the top, middle, or bottom third vertically? (determines row)
2. Is it in the left, center, or right third horizontally? (determines col)

Return your analysis as a JSON object with this exact structure:
{
  "detections": [
    {
      "damage_type": "string (e.g., hail_damage, wind_damage, missing_shingles, cracked_shingles)",
      "severity": "string (minor, moderate, or severe)",
      "grid_location": {"row": 1-3, "col": 1-3},
      "confidence": 0.0-1.0,
      "description": "detailed description of the damage"
    }
  ],
  "materials": [
    {
      "material_type": "string (e.g., asphalt_shingles, plywood_sheets, gravel)",
      "quantity": number,
      "unit": "string (pieces, sheets, piles, etc)",
      "grid_location": {"row": 1-3, "col": 1-3}
    }
  ],
  "summary": "brief overall summary of findings"
}

If you don't see any damage or materials, return empty arrays for detections and materials.
Be specific and accurate in your assessments."""

    def _generate_summary(self, detections: list, materials: list) -> str:
        """Generate a summary based on detections and materials found."""
        if not detections and not materials:
            return "No damage or materials detected in this image."

        summary_parts = []

        if detections:
            damage_types = {}
            for d in detections:
                dtype = d["damage_type"]
                damage_types[dtype] = damage_types.get(dtype, 0) + 1

            damage_desc = ", ".join([f"{count} area(s) of {dtype.replace('_', ' ')}"
                                    for dtype, count in damage_types.items()])
            summary_parts.append(f"Roof damage detected: {damage_desc}")

        if materials:
            material_desc = ", ".join([f"{m['quantity']} {m['unit']} of {m['material_type']}"
                                      for m in materials])
            summary_parts.append(f"Materials visible: {material_desc}")

        return ". ".join(summary_parts) + "."

    def _analyze_grid_cell(self, cell_data: bytes, row: int, col: int, media_type: str) -> Dict[str, Any]:
        """
        Analyze a single grid cell for roof damage.
        Returns detection info if damage found, None otherwise.
        """
        cell_base64 = base64.standard_b64encode(cell_data).decode("utf-8")

        message = self.client.messages.create(
            model="claude-3-haiku-20240307",
            max_tokens=500,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": media_type,
                                "data": cell_base64,
                            },
                        },
                        {
                            "type": "text",
                            "text": self._create_grid_cell_damage_prompt()
                        }
                    ],
                }
            ],
        )

        response_text = message.content[0].text

        # Extract JSON
        if "```json" in response_text:
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()
        elif "```" in response_text:
            json_start = response_text.find("```") + 3
            json_end = response_text.find("```", json_start)
            response_text = response_text[json_start:json_end].strip()

        result = json.loads(response_text)

        # If damage found, create detection entry
        if result.get("has_damage"):
            return {
                "damage_type": result["damage_type"],
                "severity": result["severity"],
                "grid_location": {"row": row, "col": col},
                "confidence": result["confidence"],
                "description": result["description"],
                "bounding_box": self._grid_to_bounding_box(row, col)
            }
        return None

    def analyze_photo(self, image_data: bytes, content_type: str) -> Dict[str, Any]:
        """
        Analyze a photo using Claude Vision API.

        Args:
            image_data: Raw image bytes
            content_type: MIME type (image/jpeg or image/png)

        Returns:
            Structured analysis results with detections and materials
        """
        # Get image dimensions
        width, height = self._get_image_dimensions(image_data)

        # Encode image to base64
        image_base64 = base64.standard_b64encode(image_data).decode("utf-8")

        # Determine media type for Claude API
        media_type = "image/jpeg" if "jpeg" in content_type or "jpg" in content_type else "image/png"

        # Step 1: Classify the photo type
        photo_type = self._classify_photo_type(image_data, media_type)
        print(f"[DEBUG] Photo classified as: {photo_type}")

        # Step 2: Use different analysis strategy based on photo type
        if photo_type == "roof_damage":
            # For roof damage, use segmented analysis (more accurate)
            grid_cells = self._segment_image_into_grid(image_data)

            detections = []
            for grid_key, cell_data in grid_cells.items():
                row, col = map(int, grid_key.split(','))
                detection = self._analyze_grid_cell(cell_data, row, col, "image/png")
                if detection:
                    detections.append(detection)

            # Create analysis result
            # HARD-CODED RULE: Roof damage photos NEVER have materials
            analysis_result = {
                "detections": detections,
                "materials": [],  # Always empty for roof damage
                "summary": self._generate_summary(detections, [])
            }

        else:
            # For material delivery and general construction, use full image analysis
            if photo_type == "material_delivery":
                analysis_prompt = self._create_material_delivery_prompt()
            else:
                analysis_prompt = self._create_general_construction_prompt()

            # Analyze with the appropriate prompt
            message = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=4096,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": image_base64,
                                },
                            },
                            {
                                "type": "text",
                                "text": analysis_prompt
                            }
                        ],
                    }
                ],
            )

            # Parse response
            response_text = message.content[0].text

            # Extract JSON from response (Claude might wrap it in markdown)
            if "```json" in response_text:
                json_start = response_text.find("```json") + 7
                json_end = response_text.find("```", json_start)
                response_text = response_text[json_start:json_end].strip()
            elif "```" in response_text:
                json_start = response_text.find("```") + 3
                json_end = response_text.find("```", json_start)
                response_text = response_text[json_start:json_end].strip()

            analysis_result = json.loads(response_text)

            # HARD-CODED RULES based on photo type:
            # - material_delivery photos NEVER have detections (damage)
            # - roof_damage photos NEVER have materials (already handled above)
            # - general_construction photos NEVER have materials (typically for damage inspection too)
            if photo_type == "material_delivery":
                analysis_result["detections"] = []  # Force empty detections
            elif photo_type == "general_construction":
                analysis_result["materials"] = []  # Force empty materials (focus on damage)

            # Add bounding boxes to detections and materials
            for detection in analysis_result.get("detections", []):
                grid_loc = detection["grid_location"]
                # Ensure grid values are in valid range (1-2)
                grid_loc["row"] = max(1, min(2, grid_loc.get("row", 1)))
                grid_loc["col"] = max(1, min(2, grid_loc.get("col", 1)))
                detection["bounding_box"] = self._grid_to_bounding_box(
                    grid_loc["row"], grid_loc["col"]
                )

            for material in analysis_result.get("materials", []):
                grid_loc = material["grid_location"]
                # Ensure grid values are in valid range (1-2)
                grid_loc["row"] = max(1, min(2, grid_loc.get("row", 1)))
                grid_loc["col"] = max(1, min(2, grid_loc.get("col", 1)))
                material["bounding_box"] = self._grid_to_bounding_box(
                    grid_loc["row"], grid_loc["col"]
                )

        # Add image dimensions
        analysis_result["image_dimensions"] = {
            "width": width,
            "height": height
        }

        return analysis_result
