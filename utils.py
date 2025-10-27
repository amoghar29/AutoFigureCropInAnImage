import logging

logger = logging.getLogger(__name__)

def get_coordinates(polygon: list) -> dict:
    """
    Safely calculates coordinates from a polygon list. Returns a zero-dimension
    dict if the input is invalid.
    """
    try:
        if not polygon or len(polygon) != 8:
            logger.warning(f"Invalid polygon data received: {polygon}. Returning zero dimensions.")
            return {"x": 0, "y": 0, "width": 0, "height": 0}

        x = polygon[0]
        y = polygon[1]
        width = abs(polygon[2] - polygon[0])
        height = abs(polygon[7] - polygon[1])

        return {"x": int(x), "y": int(y), "width": int(width), "height": int(height)}
    
    except (TypeError, IndexError) as e:
        logger.error(f"Error processing polygon data: {polygon}. Error: {e}")
        return {"x": 0, "y": 0, "width": 0, "height": 0}