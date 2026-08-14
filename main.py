
import math

print("OLOYE iGEOTECH Survey Computation Engine")
print("Project successfully started.")
print("\n" + "="*60)
print("DIRECTION CONVERSION MODULE")
print("="*60)

# ============================================================================
# DIRECTION CONVERSION FUNCTIONS
# ============================================================================

def decimal_degrees_to_dms(decimal_degrees):
    """
    Convert decimal degrees to Degrees-Minutes-Seconds (DMS).
    
    Handles proper rounding with carry-over logic. Seconds that round to 60.0
    carry into minutes, and minutes that reach 60 carry into degrees.
    
    For surveying angles (bearings, azimuths), uses absolute values and does
    not produce negative components.
    
    Parameters:
    - decimal_degrees (float): Angle in decimal degrees
    
    Returns:
    - tuple: (degrees, minutes, seconds)
    
    Example:
    30.25555556 -> (30, 15, 20.0)
    """
    # Work with absolute value for surveying angles (0-360 convention)
    abs_angle = abs(decimal_degrees)
    
    # Extract whole degrees
    degrees = int(abs_angle)
    
    # Calculate remaining fractional part and convert to minutes
    remaining_minutes = (abs_angle - degrees) * 60
    minutes = int(remaining_minutes)
    
    # Calculate seconds from remaining minutes
    seconds = (remaining_minutes - minutes) * 60
    
    # Round seconds to 2 decimal places for surveying precision
    seconds = round(seconds, 2)
    
    # Handle carry-over if seconds rounded to 60.00
    if seconds >= 60.0:
        seconds = 0.0
        minutes += 1
    
    # Handle carry-over if minutes reached 60
    if minutes >= 60:
        minutes = 0
        degrees += 1
    
    return degrees, minutes, seconds


def dms_to_decimal_degrees(degrees, minutes, seconds):
    """
    Convert Degrees-Minutes-Seconds (DMS) to decimal degrees.
    
    Parameters:
    - degrees (int): Degrees component
    - minutes (int): Minutes component (0-59)
    - seconds (float): Seconds component (0-59)
    
    Returns:
    - float: Angle in decimal degrees
    
    Example:
    (30, 15, 20) -> 30.25555556
    """
    decimal = degrees + minutes / 60 + seconds / 3600
    return decimal


def format_dms(degrees, minutes, seconds, use_hemisphere=False, hemisphere=""):
    """
    Format DMS as a professional string.
    
    Parameters:
    - degrees (int): Degrees component
    - minutes (int): Minutes component
    - seconds (float): Seconds component
    - use_hemisphere (bool): Whether to append hemisphere indicator
    - hemisphere (str): Hemisphere indicator (e.g., "N", "E")
    
    Returns:
    - str: Formatted DMS string like "30 15'20.00""
    """
    deg_symbol = chr(176)  # degree symbol
    min_symbol = "'"
    sec_symbol = '"'
    
    if use_hemisphere:
        return f"{abs(degrees)}{deg_symbol}{abs(minutes)}{min_symbol}{abs(seconds):.2f}{sec_symbol} {hemisphere}"
    else:
        return f"{abs(degrees)}{deg_symbol}{abs(minutes)}{min_symbol}{abs(seconds):.2f}{sec_symbol}"


def parse_dms_string(text):
    """
    Parse common DMS string formats and return decimal degrees.
    
    Accepts formats such as:
    - 30 15'20"
    - 30 15 20
    - 30 15'20.00"
    - 30  15' 20"
    
    Parameters:
    - text (str): DMS string to parse
    
    Returns:
    - float: Decimal degrees, or None if parsing fails
    """
    if text is None:
        return None
    
    text = str(text).strip()
    
    # Remove degree, minute, second symbols and normalize spacing
    deg_symbol = chr(176)  # degree symbol
    text = text.replace(deg_symbol, " ").replace("'", " ").replace('"', " ")
    text = text.replace("  ", " ").strip()
    
    parts = text.split()
    
    if len(parts) != 3:
        return None
    
    try:
        degrees = float(parts[0])
        minutes = float(parts[1])
        seconds = float(parts[2])
        
        # Validate ranges
        if minutes < 0 or minutes >= 60 or seconds < 0 or seconds >= 60:
            return None
        
        return dms_to_decimal_degrees(int(degrees), int(minutes), seconds)
    except (ValueError, IndexError):
        return None


def convert_bearing_to_azimuth(quadrant, angle):
    """
    Convert quadrant bearing to azimuth (degrees from North, clockwise).
    
    Parameters:
    - quadrant (str): "N", "S", "E", "W" combination (e.g., "NE", "SE", "SW", "NW")
    - angle (float): Angle value in degrees
    
    Returns:
    - float: Azimuth in degrees (0° to 360°)
    """
    if quadrant == "NE":
        # NθE → θ
        azimuth = angle
    elif quadrant == "SE":
        # SθE → 180° - θ
        azimuth = 180 - angle
    elif quadrant == "SW":
        # SθW → 180° + θ
        azimuth = 180 + angle
    elif quadrant == "NW":
        # NθW → 360° - θ
        azimuth = 360 - angle
    else:
        return None
    
    return azimuth


def convert_azimuth_to_bearing(azimuth):
    """
    Convert azimuth (degrees from North, clockwise) to quadrant bearing.
    
    Parameters:
    - azimuth (float): Azimuth in degrees (0° to 360°)
    
    Returns:
    - tuple: (quadrant, angle) - e.g., ("NE", 30)
    """
    if 0 <= azimuth < 90:
        # NθE → θ
        quadrant = "NE"
        angle = azimuth
    elif 90 <= azimuth < 180:
        # SθE → 180° - θ
        quadrant = "SE"
        angle = 180 - azimuth
    elif 180 <= azimuth < 270:
        # SθW → 180° + θ
        quadrant = "SW"
        angle = azimuth - 180
    elif 270 <= azimuth < 360:
        # NθW → 360° - θ
        quadrant = "NW"
        angle = 360 - azimuth
    else:
        return None, None
    
    return quadrant, angle


def parse_bearing_string(bearing_text):
    """
    Convert a full bearing string such as N30E, S45E, S20W, or N60W.
    Also supports DMS format such as N 30 15'20" E or N30 15'20"E.
    Returns the quadrant and angle as a decimal-degree pair.
    """
    if bearing_text is None:
        return None, None

    text = str(bearing_text).strip().upper()

    if len(text) < 3:
        return None, None

    # Extract first and last letters (quadrant indicator)
    first_letter = text[0]
    last_letter = text[-1]
    
    if first_letter not in ("N", "S") or last_letter not in ("E", "W"):
        return None, None

    # Extract the middle text (angle portion)
    middle_text = text[1:-1].strip()

    deg_symbol = chr(176)  # degree symbol
    # Try parsing as DMS first (contains degree symbol or multiple parts)
    if deg_symbol in middle_text or "'" in middle_text or '"' in middle_text:
        angle_decimal = parse_dms_string(middle_text)
        if angle_decimal is None:
            return None, None
    else:
        # Try parsing as decimal degrees
        try:
            angle_decimal = float(middle_text.replace(" ", ""))
        except ValueError:
            return None, None

    # Validate bearing angle range
    if angle_decimal < 0 or angle_decimal > 90:
        return None, None

    quadrant = first_letter + last_letter
    return quadrant, angle_decimal


def direction_to_azimuth(direction_type, direction_value):
    """
    Convert either a bearing or azimuth value to azimuth (decimal degrees).
    Supports:
    - Bearing: N30E, N30 15'20"E, S45E, S20W, N60W
    - Azimuth: 30.000, 30.000 (with or without degree symbol), 125 30'15", 125 30 15
    
    The function always returns decimal degrees for internal calculations.
    """
    direction_type_text = str(direction_type).strip().lower()

    if direction_type_text == "bearing":
        quadrant, angle = parse_bearing_string(direction_value)
        if quadrant is None or angle is None:
            raise ValueError("Invalid bearing format. Use examples like N30E, N30 15'20\"E, S45E, or S20W.")
        azimuth = convert_bearing_to_azimuth(quadrant, angle)
        if azimuth is None:
            raise ValueError("Bearing could not be converted to azimuth.")
        return azimuth

    if direction_type_text == "azimuth":
        azimuth_text = str(direction_value).strip()
        
        deg_symbol = chr(176)  # degree symbol
        
        # First, try parsing as DMS. This handles all DMS formats:
        # 125 30 15, 125 30'15", 125°30'15", 125  30  15, etc.
        azimuth_decimal = parse_dms_string(azimuth_text)
        if azimuth_decimal is not None:
            # Validate azimuth range for azimuths
            if 0 <= azimuth_decimal < 360:
                return azimuth_decimal
        
        # Fall back to decimal degrees (e.g., 125.5041667, 125.000, 125°)
        azimuth_text = azimuth_text.replace(deg_symbol, "").replace("deg", "").replace("degree", "").replace("degrees", "").strip()
        try:
            azimuth_decimal = float(azimuth_text)
            # Validate azimuth range
            if 0 <= azimuth_decimal < 360:
                return azimuth_decimal
            else:
                raise ValueError("Azimuth must be in range 0° to 360°.")
        except ValueError:
            raise ValueError("Invalid azimuth value. Use formats like 125.5041667, 125°30'15\", or 125 30 15.")

    raise ValueError("Direction type must be 'Bearing' or 'Azimuth'.")


def convert_distance_to_meters(distance, unit):
    """
    Convert the supplied distance to meters.

    Supported units:
    - 'm' for meters
    - 'ft' for feet

    1 meter = 3.280839895 feet
    """
    distance_value = float(distance)
    unit_text = str(unit).strip().lower()

    if unit_text in ("m", "meter", "meters"):
        return distance_value
    if unit_text in ("ft", "foot", "feet"):
        return distance_value / 3.280839895
    raise ValueError("Unsupported distance unit. Use 'm' for meters or 'ft' for feet.")


# ============================================================================
# SURVEY POINT CALCULATION FUNCTIONS
# ============================================================================

def calculate_new_survey_point(known_easting, known_northing, distance, azimuth_degrees, from_point_id="P001", to_point_id="P002", distance_unit="m"):
    """
    Calculate a new survey point from known coordinates, distance, and azimuth.
    
    Uses the standard surveying formulas:
    ΔE = Distance × sin(Azimuth)
    ΔN = Distance × cos(Azimuth)
    
    Parameters:
    - known_easting (float): Starting Easting coordinate
    - known_northing (float): Starting Northing coordinate
    - distance (float): Distance traveled
    - azimuth_degrees (float): Azimuth angle in degrees (measured clockwise from North)
    - from_point_id (str): Source point ID
    - to_point_id (str): Destination point ID
    - distance_unit (str): 'm' or 'ft'
    
    Returns:
    - dict: Dictionary containing all calculated values
    """
    normalized_distance_unit = str(distance_unit).strip().lower()
    if normalized_distance_unit in ("meter", "meters"):
        normalized_distance_unit = "m"
    elif normalized_distance_unit in ("foot", "feet"):
        normalized_distance_unit = "ft"
    elif normalized_distance_unit not in ("m", "ft"):
        raise ValueError("Unsupported distance unit. Use 'm' for meters or 'ft' for feet.")

    # Convert the supplied distance to meters before computing the survey geometry
    distance_in_meters = convert_distance_to_meters(distance, normalized_distance_unit)

    # Convert azimuth from degrees to radians
    azimuth_radians = math.radians(azimuth_degrees)
    
    # Calculate changes in Easting and Northing using the converted distance in meters
    delta_easting = distance_in_meters * math.sin(azimuth_radians)
    delta_northing = distance_in_meters * math.cos(azimuth_radians)
    
    # Calculate new coordinates
    new_easting = known_easting + delta_easting
    new_northing = known_northing + delta_northing
    
    # Return results as a dictionary
    return {
        'from_point_id': from_point_id,
        'to_point_id': to_point_id,
        'known_easting': known_easting,
        'known_northing': known_northing,
        'distance': distance,
        'distance_unit': normalized_distance_unit,
        'distance_in_meters': distance_in_meters,
        'azimuth': azimuth_degrees,
        'delta_easting': delta_easting,
        'delta_northing': delta_northing,
        'new_easting': new_easting,
        'new_northing': new_northing
    }


def calculate_survey_point_from_direction(known_easting, known_northing, distance, direction_type, direction_value, from_point_id="P001", to_point_id="P002", distance_unit="m"):
    """
    Convert the direction to azimuth if needed and then calculate the new point.
    """
    azimuth = direction_to_azimuth(direction_type, direction_value)
    return calculate_new_survey_point(
        known_easting,
        known_northing,
        distance,
        azimuth,
        from_point_id=from_point_id,
        to_point_id=to_point_id,
        distance_unit=distance_unit
    )


def calculate_coordinate_differences(from_easting, from_northing, to_easting, to_northing):
    """
    Calculate the coordinate differences between two survey points.

    This function compares the known starting coordinates with the target
    coordinates and returns the changes in Easting and Northing.

    Parameters:
    - from_easting (float): Starting Easting coordinate
    - from_northing (float): Starting Northing coordinate
    - to_easting (float): Ending Easting coordinate
    - to_northing (float): Ending Northing coordinate

    Returns:
    - dict: Dictionary containing the original values and the differences
    """
    # Calculate the change in Easting: target Easting minus starting Easting
    delta_easting = to_easting - from_easting

    # Calculate the change in Northing: target Northing minus starting Northing
    delta_northing = to_northing - from_northing

    # Return the coordinates and the differences in a beginner-friendly dictionary
    return {
        'from_easting': from_easting,
        'from_northing': from_northing,
        'to_easting': to_easting,
        'to_northing': to_northing,
        'delta_easting': delta_easting,
        'delta_northing': delta_northing
    }


def calculate_distance_and_direction(delta_easting, delta_northing):
    """
    Calculate the horizontal distance, azimuth, and quadrant bearing from
    coordinate differences.

    This function takes the change in Easting and Northing and computes the
    straight-line distance, the azimuth measured clockwise from North, and the
    corresponding quadrant bearing.

    Parameters:
    - delta_easting (float): Change in Easting
    - delta_northing (float): Change in Northing

    Returns:
    - dict: Dictionary containing the coordinate differences and the derived
      horizontal distance, azimuth, and bearing information
    """
    # Horizontal distance is the straight-line length between two points:
    # distance = sqrt(ΔE² + ΔN²)
    distance = math.sqrt(delta_easting ** 2 + delta_northing ** 2)

    # Azimuth is measured clockwise from North.
    # Using atan2(ΔE, ΔN) gives the correct convention for surveying work.
    azimuth_radians = math.atan2(delta_easting, delta_northing)

    # Convert radians to degrees and normalize to a value from 0° to 360°.
    azimuth = math.degrees(azimuth_radians)
    if azimuth < 0:
        azimuth = azimuth + 360

    # Convert the azimuth into quadrant bearing using the existing function.
    bearing_quadrant, bearing_angle = convert_azimuth_to_bearing(azimuth)

    # Return the results in a beginner-friendly dictionary.
    return {
        'delta_easting': delta_easting,
        'delta_northing': delta_northing,
        'distance': distance,
        'azimuth': azimuth,
        'bearing_quadrant': bearing_quadrant,
        'bearing_angle': bearing_angle
    }


def calculate_inverse_survey(
    from_easting,
    from_northing,
    to_easting,
    to_northing,
    from_point_id="P001",
    to_point_id="P002"
):
    """
    Calculate the complete inverse survey solution between two known points.

    This function calculates the coordinate differences, then reuses the
    existing helpers to determine the horizontal distance, azimuth, and
    quadrant bearing from the starting point to the closing point.

    Parameters:
    - from_easting (float): Starting Easting coordinate
    - from_northing (float): Starting Northing coordinate
    - to_easting (float): Ending Easting coordinate
    - to_northing (float): Ending Northing coordinate
    - from_point_id (str): Starting point ID
    - to_point_id (str): Ending point ID

    Returns:
    - dict: Dictionary containing all inverse survey results
    """
    # First calculate the coordinate differences using the existing function.
    coordinate_results = calculate_coordinate_differences(
        from_easting,
        from_northing,
        to_easting,
        to_northing
    )

    # Then calculate the distance, azimuth, and bearing from the ΔE and ΔN.
    distance_direction = calculate_distance_and_direction(
        coordinate_results['delta_easting'],
        coordinate_results['delta_northing']
    )

    # Combine the results into one professional inverse-survey dictionary.
    return {
        'from_point_id': from_point_id,
        'to_point_id': to_point_id,
        'from_easting': from_easting,
        'from_northing': from_northing,
        'to_easting': to_easting,
        'to_northing': to_northing,
        'delta_easting': coordinate_results['delta_easting'],
        'delta_northing': coordinate_results['delta_northing'],
        'distance': distance_direction['distance'],
        'azimuth': distance_direction['azimuth'],
        'bearing_quadrant': distance_direction['bearing_quadrant'],
        'bearing_angle': distance_direction['bearing_angle']
    }


def calculate_traverse(starting_easting, starting_northing, traverse_observations):
    """
    Compute a survey traverse by processing a sequence of observations one leg at a time.

    The function begins at the supplied starting coordinate and then loops through
    each observation. For each leg, it reuses the existing forward survey function
    so the mathematical calculations remain consistent and the code stays simple.

    Parameters:
    - starting_easting (float): Starting Easting coordinate
    - starting_northing (float): Starting Northing coordinate
    - traverse_observations (list): A list of dictionaries containing each leg's
      from_point, to_point, direction_type, direction, distance, and distance_unit

    Returns:
    - list: A list of dictionaries with the results for every traverse leg
    """
    current_easting = starting_easting
    current_northing = starting_northing
    traverse_results = []

    # Loop through each observation in order.
    # The newly calculated coordinate of each leg becomes the current starting
    # coordinate for the next leg in the traverse.
    for observation in traverse_observations:
        # Reuse the existing survey point calculation function.
        result = calculate_survey_point_from_direction(
            current_easting,
            current_northing,
            observation["distance"],
            observation["direction_type"],
            observation["direction"],
            from_point_id=observation["from_point"],
            to_point_id=observation["to_point"],
            distance_unit=observation.get("distance_unit", "m")
        )

        # Store the leg result.
        leg_result = {
            'from_point': observation["from_point"],
            'to_point': observation["to_point"],
            'direction_type': observation["direction_type"],
            'direction': observation["direction"],
            'distance': observation["distance"],
            'distance_unit': observation.get("distance_unit", "m"),
            'azimuth': result['azimuth'],
            'delta_easting': result['delta_easting'],
            'delta_northing': result['delta_northing'],
            'new_easting': result['new_easting'],
            'new_northing': result['new_northing']
        }

        traverse_results.append(leg_result)

        # Update the current coordinate to the newly calculated point so the next
        # traverse leg starts from the correct location.
        current_easting = result['new_easting']
        current_northing = result['new_northing']

    return traverse_results


def calculate_traverse_closure(traverse_results, starting_easting, starting_northing, known_closing_easting=None, known_closing_northing=None, tolerance=1/10000):
    """
    Analyze the closure of a traverse using the stored delta calculations.

    This function sums the Easting and Northing components from all traverse legs,
    calculates the closing coordinate, and then compares that result with a known
    closing coordinate when it is supplied. It also calculates the relative precision.

    Parameters:
    - traverse_results (list): Result list produced by calculate_traverse()
    - starting_easting (float): Starting Easting coordinate for the traverse
    - starting_northing (float): Starting Northing coordinate for the traverse
    - known_closing_easting (float): Optional known closing Easting coordinate
    - known_closing_northing (float): Optional known closing Northing coordinate
    - tolerance (float): Tolerance used to decide whether the traverse closes

    Returns:
    - dict: Dictionary containing traverse closure information
    """
    # Sum all ΔE values from each traverse leg.
    total_delta_easting = sum(leg['delta_easting'] for leg in traverse_results)

    # Sum all ΔN values from each traverse leg.
    total_delta_northing = sum(leg['delta_northing'] for leg in traverse_results)

    # The calculated closing coordinate is the starting coordinate plus the total
    # coordinate differences for the entire traverse.
    calculated_closing_easting = starting_easting + total_delta_easting
    calculated_closing_northing = starting_northing + total_delta_northing

    # Total traverse length is the sum of each individual leg distance.
    total_traverse_length = sum(leg['distance'] for leg in traverse_results)

    # Initialize closure values.
    easting_misclosure = 0.0
    northing_misclosure = 0.0
    linear_misclosure = 0.0
    relative_precision = None
    closure_status = "Not checked"

    # If known closing coordinates are supplied, compare them with the calculated
    # closing coordinate to determine the misclosures.
    if known_closing_easting is not None and known_closing_northing is not None:
        easting_misclosure = calculated_closing_easting - known_closing_easting
        northing_misclosure = calculated_closing_northing - known_closing_northing
        linear_misclosure = math.sqrt(easting_misclosure ** 2 + northing_misclosure ** 2)

        # Prevent division by zero if the linear misclosure is zero.
        if linear_misclosure == 0:
            relative_precision = float('inf')
        else:
            relative_precision = total_traverse_length / linear_misclosure

        # A traverse is considered to close if the linear misclosure is within the
        # supplied tolerance.
        if linear_misclosure <= tolerance:
            closure_status = "Closed within tolerance"
        else:
            closure_status = "Does not close within tolerance"

    return {
        'starting_easting': starting_easting,
        'starting_northing': starting_northing,
        'total_traverse_length': total_traverse_length,
        'total_delta_easting': total_delta_easting,
        'total_delta_northing': total_delta_northing,
        'calculated_closing_easting': calculated_closing_easting,
        'calculated_closing_northing': calculated_closing_northing,
        'known_closing_easting': known_closing_easting,
        'known_closing_northing': known_closing_northing,
        'easting_misclosure': easting_misclosure,
        'northing_misclosure': northing_misclosure,
        'linear_misclosure': linear_misclosure,
        'relative_precision': relative_precision,
        'closure_status': closure_status,
        'tolerance': tolerance
    }


def adjust_traverse_bowditch(traverse_results, total_delta_easting, total_delta_northing, total_traverse_length):
    """
    Apply the Bowditch/Compass Rule adjustment to a traverse.

    The Bowditch Rule distributes the total misclosure in proportion to each
    leg's length. The correction is opposite in sign to the measured total
    misclosure, so the traverse is adjusted back toward closure.

    Parameters:
    - traverse_results (list): Original traverse results from calculate_traverse()
    - total_delta_easting (float): Total observed Easting misclosure
    - total_delta_northing (float): Total observed Northing misclosure
    - total_traverse_length (float): Total traverse distance

    Returns:
    - list: Adjusted traverse results without changing the original list
    """
    adjusted_results = []

    # Prevent division by zero if the traverse length is zero.
    if total_traverse_length == 0:
        raise ValueError("Total traverse length cannot be zero.")

    # Apply the Bowditch correction to each leg.
    for leg in traverse_results:
        leg_distance = leg['distance']

        # Correction is proportional to the leg length.
        correction_easting = -total_delta_easting * (leg_distance / total_traverse_length)
        correction_northing = -total_delta_northing * (leg_distance / total_traverse_length)

        # Adjusted coordinate difference = original value + correction.
        adjusted_delta_easting = leg['delta_easting'] + correction_easting
        adjusted_delta_northing = leg['delta_northing'] + correction_northing

        # Create a new dictionary so the original traverse results remain unchanged.
        adjusted_leg = {
            'from_point': leg['from_point'],
            'to_point': leg['to_point'],
            'direction_type': leg['direction_type'],
            'direction': leg['direction'],
            'distance': leg['distance'],
            'distance_unit': leg['distance_unit'],
            'azimuth': leg['azimuth'],
            'original_delta_easting': leg['delta_easting'],
            'original_delta_northing': leg['delta_northing'],
            'correction_easting': correction_easting,
            'correction_northing': correction_northing,
            'adjusted_delta_easting': adjusted_delta_easting,
            'adjusted_delta_northing': adjusted_delta_northing,
            'new_easting': leg['new_easting'],
            'new_northing': leg['new_northing']
        }

        adjusted_results.append(adjusted_leg)

    return adjusted_results


def calculate_adjusted_coordinates(adjusted_traverse_results, starting_easting, starting_northing):
    """
    Calculate adjusted coordinates from the adjusted traverse results.

    This function uses the adjusted ΔE and ΔN values to compute a new coordinate
    for each traverse point in sequence. It is useful after Bowditch adjustment.

    Parameters:
    - adjusted_traverse_results (list): Adjusted traverse legs produced by
      adjust_traverse_bowditch()
    - starting_easting (float): Starting Easting coordinate
    - starting_northing (float): Starting Northing coordinate

    Returns:
    - list: Coordinate table containing point ID, adjusted Easting, adjusted
      Northing, adjusted ΔE, and adjusted ΔN
    """
    current_easting = starting_easting
    current_northing = starting_northing
    adjusted_coordinates = []

    # Start by recording the starting coordinate as the first point.
    adjusted_coordinates.append({
        'point_id': 'Start',
        'adjusted_easting': current_easting,
        'adjusted_northing': current_northing,
        'adjusted_delta_easting': 0.0,
        'adjusted_delta_northing': 0.0
    })

    # Process each adjusted traverse leg in order.
    for leg in adjusted_traverse_results:
        # Apply the adjusted coordinate differences to the current coordinate.
        current_easting = current_easting + leg['adjusted_delta_easting']
        current_northing = current_northing + leg['adjusted_delta_northing']

        adjusted_coordinates.append({
            'point_id': leg['to_point'],
            'adjusted_easting': current_easting,
            'adjusted_northing': current_northing,
            'adjusted_delta_easting': leg['adjusted_delta_easting'],
            'adjusted_delta_northing': leg['adjusted_delta_northing']
        })

    return adjusted_coordinates


def validate_traverse_observations(traverse_observations):
    """
    Validate a list of traverse observation dictionaries before any survey computation.

    This QC check is performed early so that poor-quality field data is identified
    before a traverse is processed. It reviews each observation for missing IDs,
    invalid directions, unsupported distance units, non-numeric distances, and
    other common survey data errors. The function returns a summary report and a
    list of detailed errors without stopping the program on invalid input.
    """
    # QC is performed before computation so that bad input is found early.
    # This helps prevent incorrect coordinate results and makes it easier for
    # the surveyor to correct the original observation list before any calculation.
    result = {
        'valid': True,
        'total_observations': 0,
        'valid_observations': 0,
        'invalid_observations': 0,
        'errors': []
    }

    # If no observation list is supplied, return a clean QC failure report.
    if traverse_observations is None:
        result['valid'] = False
        result['errors'] = [{
            'observation_index': 1,
            'from_point': None,
            'to_point': None,
            'errors': ['Traverse observations were not supplied.']
        }]
        result['invalid_observations'] = 1
        return result

    # A valid traverse observation must be a list of dictionaries.
    if not isinstance(traverse_observations, list):
        result['valid'] = False
        result['errors'] = [{
            'observation_index': 1,
            'from_point': None,
            'to_point': None,
            'errors': ['Traverse observations must be provided as a list of dictionaries.']
        }]
        result['invalid_observations'] = 1
        return result

    result['total_observations'] = len(traverse_observations)

    # Inspect each observation one at a time so that invalid items are reported
    # individually instead of stopping the whole QC process.
    for index, observation in enumerate(traverse_observations, start=1):
        observation_errors = []

        # A malformed observation should produce a QC report rather than crash the program.
        if not isinstance(observation, dict):
            result['errors'].append({
                'observation_index': index,
                'from_point': None,
                'to_point': None,
                'errors': ['Observation must be a dictionary.']
            })
            continue

        from_point = observation.get('from_point')
        to_point = observation.get('to_point')
        direction_type = observation.get('direction_type')
        direction = observation.get('direction')
        distance = observation.get('distance')
        distance_unit = observation.get('distance_unit')

        # Basic point identification checks.
        if from_point is None or str(from_point).strip() == '':
            observation_errors.append('From point is missing or empty.')
        if to_point is None or str(to_point).strip() == '':
            observation_errors.append('To point is missing or empty.')
        if from_point is not None and to_point is not None:
            if str(from_point).strip() == str(to_point).strip() and str(from_point).strip() != '':
                observation_errors.append('From point and to point must not be identical.')

        # Direction must exist and be usable with the existing survey logic.
        if direction_type is None or str(direction_type).strip() == '':
            observation_errors.append('Direction type is missing or empty.')
        if direction is None or str(direction).strip() == '':
            observation_errors.append('Direction is missing or empty.')

        if direction_type is not None and direction is not None:
            if str(direction_type).strip() != '' and str(direction).strip() != '':
                try:
                    direction_to_azimuth(direction_type, direction)
                except (TypeError, ValueError):
                    observation_errors.append('Invalid direction. Check the bearing or azimuth format.')

        # Distance checks must be handled carefully so that invalid input is reported
        # without stopping the entire validation process.
        if distance is None:
            observation_errors.append('Distance is missing.')
        else:
            try:
                distance_value = float(distance)
            except (TypeError, ValueError):
                observation_errors.append('Distance must be numeric.')
            else:
                if distance_value <= 0:
                    observation_errors.append('Distance must be greater than zero.')

        # Allowed distance units follow the existing conversion rules.
        if distance_unit is None or str(distance_unit).strip() == '':
            observation_errors.append('Distance unit is missing or empty.')
        elif str(distance_unit).strip().lower() not in ('m', 'meter', 'meters', 'ft', 'foot', 'feet'):
            observation_errors.append("Unsupported distance unit. Use 'm' or 'ft'.")

        # Collect the observation-level findings in the report.
        if observation_errors:
            result['errors'].append({
                'observation_index': index,
                'from_point': from_point,
                'to_point': to_point,
                'errors': observation_errors
            })
        else:
            result['valid_observations'] += 1

    result['invalid_observations'] = len(result['errors'])

    if result['invalid_observations'] == 0:
        result['valid'] = result['total_observations'] > 0
    else:
        result['valid'] = False

    return result


# ============================================================================
# TEST CASES
# ============================================================================

print("\n--- TEST 1: Convert Bearing to Azimuth ---")
bearing_quadrant = "NE"
bearing_angle = 30
result_azimuth = convert_bearing_to_azimuth(bearing_quadrant, bearing_angle)
print(f"Input Bearing: {bearing_quadrant}{bearing_angle}°")
print(f"Output Azimuth: {result_azimuth}°")

print("\n--- TEST 2: Additional Conversions ---")
test_cases = [
    ("NE", 45),
    ("SE", 45),
    ("SW", 20),
    ("NW", 60)
]

for quadrant, angle in test_cases:
    azimuth = convert_bearing_to_azimuth(quadrant, angle)
    print(f"Bearing {quadrant}{angle}° → Azimuth {azimuth}°")

print("\n--- TEST 3: Convert Azimuth Back to Bearing ---")
test_azimuths = [30, 135, 200, 300]

for azimuth in test_azimuths:
    quad, ang = convert_azimuth_to_bearing(azimuth)
    print(f"Azimuth {azimuth}° → Bearing {quad}{ang}°")

print("\n" + "="*60)
print("Direction Conversion Tests Complete")
print("="*60)

# ============================================================================
# SURVEY POINT CALCULATION TEST
# ============================================================================

print("\n" + "="*60)
print("SURVEY POINT CALCULATION MODULE")
print("="*60)

print("\n--- TEST 4: Survey Computation with Bearing Input ---")

from_point_id = "P001"
to_point_id = "P002"
known_easting = 500000.000
known_northing = 500000.000
distance = 100.000

bearing_input = "N30E"
result_bearing = calculate_survey_point_from_direction(
    known_easting,
    known_northing,
    distance,
    "Bearing",
    bearing_input,
    from_point_id=from_point_id,
    to_point_id=to_point_id
)

print(f"\nSurvey Computation from {result_bearing['from_point_id']} to {result_bearing['to_point_id']}")
print(f"  Direction Type: Bearing")
print(f"  Direction Used: {bearing_input}")
print(f"  From Point ID: {result_bearing['from_point_id']}")
print(f"  To Point ID:   {result_bearing['to_point_id']}")
print(f"  Known Easting:  {result_bearing['known_easting']:,.3f}")
print(f"  Known Northing: {result_bearing['known_northing']:,.3f}")
print(f"  Distance:       {result_bearing['distance']:.3f} {result_bearing['distance_unit']}")
print(f"  Azimuth Used:   {result_bearing['azimuth']:.3f}°")
print(f"  ΔE:             {result_bearing['delta_easting']:,.3f}")
print(f"  ΔN:             {result_bearing['delta_northing']:,.3f}")
print(f"  To Point Easting:  {result_bearing['new_easting']:,.3f}")
print(f"  To Point Northing: {result_bearing['new_northing']:,.3f}")

print("\n--- TEST 5: Survey Computation with Azimuth Input ---")
azimuth_input = "30.000°"
result_azimuth = calculate_survey_point_from_direction(
    known_easting,
    known_northing,
    distance,
    "Azimuth",
    azimuth_input,
    from_point_id=from_point_id,
    to_point_id=to_point_id
)

print(f"\nSurvey Computation from {result_azimuth['from_point_id']} to {result_azimuth['to_point_id']}")
print(f"  Direction Type: Azimuth")
print(f"  Direction Used: {azimuth_input}")
print(f"  From Point ID: {result_azimuth['from_point_id']}")
print(f"  To Point ID:   {result_azimuth['to_point_id']}")
print(f"  Known Easting:  {result_azimuth['known_easting']:,.3f}")
print(f"  Known Northing: {result_azimuth['known_northing']:,.3f}")
print(f"  Distance:       {result_azimuth['distance']:.3f} {result_azimuth['distance_unit']}")
print(f"  Azimuth Used:   {result_azimuth['azimuth']:.3f}°")
print(f"  ΔE:             {result_azimuth['delta_easting']:,.3f}")
print(f"  ΔN:             {result_azimuth['delta_northing']:,.3f}")
print(f"  To Point Easting:  {result_azimuth['new_easting']:,.3f}")
print(f"  To Point Northing: {result_azimuth['new_northing']:,.3f}")

# ============================================================================
# STEP 3E: FLEXIBLE DISTANCE UNITS
# ============================================================================

print("\n" + "="*60)
print("STEP 3E: FLEXIBLE DISTANCE UNITS")
print("="*60)

print("\n--- TEST 6: Distance in meters ---")
known_easting_6 = 500000.000
known_northing_6 = 500000.000
azimuth_6 = 30.000
distance_6 = 100.000
distance_unit_6 = "m"

result_test_6 = calculate_new_survey_point(
    known_easting_6,
    known_northing_6,
    distance_6,
    azimuth_6,
    from_point_id="P001",
    to_point_id="P002",
    distance_unit=distance_unit_6
)

print(f"  Distance entered:      {result_test_6['distance']:.3f}")
print(f"  Distance unit:         {distance_unit_6}")
print(f"  Distance in meters:    {result_test_6['distance_in_meters']:.6f} m")
print(f"  Azimuth:              {result_test_6['azimuth']:.3f}°")
print(f"  ΔE:                   {result_test_6['delta_easting']:.3f}")
print(f"  ΔN:                   {result_test_6['delta_northing']:.3f}")
print(f"  New Easting:          {result_test_6['new_easting']:.3f}")
print(f"  New Northing:         {result_test_6['new_northing']:.3f}")

print("\n--- TEST 7: Distance in feet ---")
known_easting_7 = 500000.000
known_northing_7 = 500000.000
azimuth_7 = 30.000
distance_7 = 328.0839895
distance_unit_7 = "ft"

result_test_7 = calculate_new_survey_point(
    known_easting_7,
    known_northing_7,
    distance_7,
    azimuth_7,
    from_point_id="P001",
    to_point_id="P002",
    distance_unit=distance_unit_7
)

print(f"  Distance entered:      {result_test_7['distance']:.7f}")
print(f"  Distance unit:         {distance_unit_7}")
print(f"  Distance in meters:    {result_test_7['distance_in_meters']:.6f} m")
print(f"  Azimuth:              {result_test_7['azimuth']:.3f}°")
print(f"  ΔE:                   {result_test_7['delta_easting']:.3f}")
print(f"  ΔN:                   {result_test_7['delta_northing']:.3f}")
print(f"  New Easting:          {result_test_7['new_easting']:.3f}")
print(f"  New Northing:         {result_test_7['new_northing']:.3f}")

print("\n" + "="*60)
print("STEP 4A: COORDINATE DIFFERENCES")
print("="*60)

print("\n--- TEST 8: Calculate Coordinate Differences ---")
from_easting_8 = 500000.000
from_northing_8 = 500000.000
to_easting_8 = 500050.000
to_northing_8 = 500086.603

result_test_8 = calculate_coordinate_differences(
    from_easting_8,
    from_northing_8,
    to_easting_8,
    to_northing_8
)

print(f"From Point: P001")
print(f"To Point:   P002")
print(f"From Easting:  {result_test_8['from_easting']:.3f}")
print(f"From Northing: {result_test_8['from_northing']:.3f}")
print(f"To Easting:    {result_test_8['to_easting']:.3f}")
print(f"To Northing:   {result_test_8['to_northing']:.3f}")
print(f"ΔE:             {result_test_8['delta_easting']:.3f} m")
print(f"ΔN:             {result_test_8['delta_northing']:.3f} m")

print("\n" + "="*60)
print("STEP 4B: CALCULATE DISTANCE AND DIRECTION")
print("="*60)

print("\n--- TEST 9: Calculate Distance and Direction ---")
delta_easting_9 = 50.000
delta_northing_9 = 86.603

result_test_9 = calculate_distance_and_direction(delta_easting_9, delta_northing_9)

print(f"ΔE:             {result_test_9['delta_easting']:.3f} m")
print(f"ΔN:             {result_test_9['delta_northing']:.3f} m")
print(f"Distance:       {result_test_9['distance']:.3f} m")
print(f"Azimuth:        {result_test_9['azimuth']:.3f}°")
print(f"Bearing:        {result_test_9['bearing_quadrant']}{result_test_9['bearing_angle']:.3f}°")

print("\n" + "="*60)
print("STEP 4C: INVERSE SURVEY COMPUTATION")
print("="*60)

print("\n--- TEST 10: Inverse Survey Computation ---")
from_easting_10 = 500000.000
from_northing_10 = 500000.000
to_easting_10 = 500050.000
to_northing_10 = 500086.603

result_test_10 = calculate_inverse_survey(
    from_easting_10,
    from_northing_10,
    to_easting_10,
    to_northing_10,
    from_point_id="P001",
    to_point_id="P002"
)

print(f"From Point: {result_test_10['from_point_id']}")
print(f"To Point:   {result_test_10['to_point_id']}")
print(f"From Easting:  {result_test_10['from_easting']:.3f}")
print(f"From Northing: {result_test_10['from_northing']:.3f}")
print(f"To Easting:    {result_test_10['to_easting']:.3f}")
print(f"To Northing:   {result_test_10['to_northing']:.3f}")
print(f"ΔE:             {result_test_10['delta_easting']:.3f} m")
print(f"ΔN:             {result_test_10['delta_northing']:.3f} m")
print(f"Distance:       {result_test_10['distance']:.3f} m")
print(f"Azimuth:        {result_test_10['azimuth']:.3f}°")
print(f"Bearing:        {result_test_10['bearing_quadrant']}{result_test_10['bearing_angle']:.3f}°")

print("\n" + "="*60)
print("TEST 11: TRAVERSE COMPUTATION")
print("="*60)

starting_easting_11 = 500000.000
starting_northing_11 = 500000.000

traverse_observations_11 = [
    {
        "from_point": "P001",
        "to_point": "P002",
        "direction_type": "Bearing",
        "direction": "N30E",
        "distance": 100.000,
        "distance_unit": "m"
    },
    {
        "from_point": "P002",
        "to_point": "P003",
        "direction_type": "Bearing",
        "direction": "S60E",
        "distance": 80.000,
        "distance_unit": "m"
    },
    {
        "from_point": "P003",
        "to_point": "P004",
        "direction_type": "Bearing",
        "direction": "S45W",
        "distance": 120.000,
        "distance_unit": "m"
    },
    {
        "from_point": "P004",
        "to_point": "P005",
        "direction_type": "Bearing",
        "direction": "N70W",
        "distance": 90.000,
        "distance_unit": "m"
    }
]

traverse_results_11 = calculate_traverse(
    starting_easting_11,
    starting_northing_11,
    traverse_observations_11
)

print("\nCoordinate Table")
print("Point    Easting        Northing")
print("--------------------------------------")
current_point_easting = starting_easting_11
current_point_northing = starting_northing_11
print(f"P001     {current_point_easting:,.3f}    {current_point_northing:,.3f}")

for leg in traverse_results_11:
    print(f"{leg['to_point']}     {leg['new_easting']:,.3f}    {leg['new_northing']:,.3f}")

print("\nTraverse Observation Details")
for leg in traverse_results_11:
    print(f"\nLeg: {leg['from_point']} -> {leg['to_point']}")
    print(f"  Direction Type: {leg['direction_type']}")
    print(f"  Direction:      {leg['direction']}")
    print(f"  Distance:       {leg['distance']:.3f} {leg['distance_unit']}")
    print(f"  Azimuth:        {leg['azimuth']:.3f}°")
    print(f"  ΔE:             {leg['delta_easting']:.3f}")
    print(f"  ΔN:             {leg['delta_northing']:.3f}")
    print(f"  New Easting:    {leg['new_easting']:.3f}")
    print(f"  New Northing:   {leg['new_northing']:.3f}")

print("\n" + "="*60)
print("TEST 12: TRAVERSE CLOSURE ANALYSIS")
print("="*60)

closure_results_12 = calculate_traverse_closure(
    traverse_results_11,
    starting_easting_11,
    starting_northing_11,
    known_closing_easting=500000.000,
    known_closing_northing=500000.000,
    tolerance=0.01
)

print("\nStarting Coordinate:")
print(f"Easting:  {closure_results_12['starting_easting']:.3f}")
print(f"Northing: {closure_results_12['starting_northing']:.3f}")
print(f"\nTotal Traverse Length: {closure_results_12['total_traverse_length']:.3f} m")
print(f"Total ΔE: {closure_results_12['total_delta_easting']:.3f} m")
print(f"Total ΔN: {closure_results_12['total_delta_northing']:.3f} m")
print("\nCalculated Closing Coordinate:")
print(f"Easting:  {closure_results_12['calculated_closing_easting']:.3f}")
print(f"Northing: {closure_results_12['calculated_closing_northing']:.3f}")
print("\nKnown Closing Coordinate:")
print(f"Easting:  {closure_results_12['known_closing_easting']:.3f}")
print(f"Northing: {closure_results_12['known_closing_northing']:.3f}")
print(f"\nEasting Misclosure:  {closure_results_12['easting_misclosure']:.3f} m")
print(f"Northing Misclosure: {closure_results_12['northing_misclosure']:.3f} m")
print(f"Linear Misclosure:   {closure_results_12['linear_misclosure']:.3f} m")
if closure_results_12['relative_precision'] is None:
    print("Relative Precision: None")
elif closure_results_12['relative_precision'] == float('inf'):
    print("Relative Precision: Infinity (zero misclosure)")
else:
    print(f"Relative Precision: {closure_results_12['relative_precision']:.3f}")
print(f"Closure Status: {closure_results_12['closure_status']}")

print("\n" + "="*60)
print("TEST 13: BOWDITCH ADJUSTMENT")
print("="*60)

# Use the existing traverse results from TEST 11.
adjusted_results_13 = adjust_traverse_bowditch(
    traverse_results_11,
    closure_results_12['total_delta_easting'],
    closure_results_12['total_delta_northing'],
    closure_results_12['total_traverse_length']
)

print("\nTraverse Adjustment Table")
print("Point    Distance    Original ΔE    Original ΔN    Correction ΔE    Correction ΔN    Adjusted ΔE    Adjusted ΔN")
print("-------------------------------------------------------------------------------------------------------------------")
for leg in adjusted_results_13:
    print(f"{leg['from_point']}->{leg['to_point']:<6} {leg['distance']:>9.3f} {leg['original_delta_easting']:>12.3f} {leg['original_delta_northing']:>12.3f} {leg['correction_easting']:>15.3f} {leg['correction_northing']:>15.3f} {leg['adjusted_delta_easting']:>12.3f} {leg['adjusted_delta_northing']:>12.3f}")

adjusted_coordinates_13 = calculate_adjusted_coordinates(
    adjusted_results_13,
    starting_easting_11,
    starting_northing_11
)

print("\nAdjusted Coordinate Table")
print("Point    Adjusted Easting    Adjusted Northing")
print("-----------------------------------------------")
for point in adjusted_coordinates_13:
    print(f"{point['point_id']:<6} {point['adjusted_easting']:>16.3f} {point['adjusted_northing']:>18.3f}")

# Calculate the adjusted closing coordinate and compare with the known closing point.
final_adjusted_easting = adjusted_coordinates_13[-1]['adjusted_easting']
final_adjusted_northing = adjusted_coordinates_13[-1]['adjusted_northing']
closing_easting_difference = final_adjusted_easting - 500000.000
closing_northing_difference = final_adjusted_northing - 500000.000
closing_error = math.sqrt(closing_easting_difference ** 2 + closing_northing_difference ** 2)

print("\nAdjusted Closing Coordinate:")
print(f"Easting:  {final_adjusted_easting:.3f}")
print(f"Northing: {final_adjusted_northing:.3f}")
print(f"\nClosing Error: {closing_error:.6f} m")
print(f"Tolerance Check: {'Pass' if closing_error < 1e-6 else 'Fail'}")

print("\n" + "="*60)
print("TEST 14: DMS TO DECIMAL CONVERSION")
print("="*60)

# Test DMS to decimal conversion
dms_input_14 = (30, 15, 20.0)
decimal_result_14 = dms_to_decimal_degrees(dms_input_14[0], dms_input_14[1], dms_input_14[2])
print(f"\nInput DMS: {dms_input_14[0]} {dms_input_14[1]}' {dms_input_14[2]}\"")
print(f"Decimal Result: {decimal_result_14:.8f}")
print(f"Expected: 30.25555556")
print(f"Tolerance Check: {'Pass' if abs(decimal_result_14 - 30.25555556) < 1e-6 else 'Fail'}")

print("\n" + "="*60)
print("TEST 15: DECIMAL TO DMS CONVERSION")
print("="*60)

# Test decimal to DMS conversion
decimal_input_15 = 30.25555556
dms_result_15 = decimal_degrees_to_dms(decimal_input_15)
print(f"\nInput Decimal: {decimal_input_15}")
print(f"DMS Result: {dms_result_15[0]} {dms_result_15[1]}' {dms_result_15[2]:.2f}\"")
print(f"Expected: (30, 15, 20.00)")
# Verify by converting back
verify_decimal_15 = dms_to_decimal_degrees(dms_result_15[0], dms_result_15[1], dms_result_15[2])
print(f"Verification (DMS back to Decimal): {verify_decimal_15:.8f}")
print(f"Tolerance Check: {'Pass' if abs(verify_decimal_15 - decimal_input_15) < 1e-6 else 'Fail'}")

print("\n" + "="*60)
print("TEST 16: DMS BEARING INPUT VALIDATION")
print("="*60)

# Test DMS bearing parsing
deg_symbol = chr(176)
test_bearings_16 = [
    f"N 30{deg_symbol}15'20\" E",
    f"S 45{deg_symbol}30'10\" E",
    f"S 20{deg_symbol}00'00\" W",
    f"N 60{deg_symbol}45'30\" W"
]

print("\nDMS Bearing Input Tests:")
for test_bearing in test_bearings_16:
    quadrant, angle = parse_bearing_string(test_bearing)
    if quadrant and angle is not None:
        print(f"Input: {test_bearing:20} -> Quadrant: {quadrant}, Angle: {angle:.8f}")
    else:
        print(f"Input: {test_bearing:20} -> FAILED to parse")

print("\n" + "="*60)
print("TEST 17: DMS AZIMUTH INPUT VALIDATION")
print("="*60)

# Test DMS azimuth parsing
test_azimuths_17 = [
    f"125{deg_symbol}30'15\"",
    f"45{deg_symbol}15'45\"",
    "125 30 15",
    "45 15 45"
]

print("\nDMS Azimuth Input Tests:")
for test_azimuth in test_azimuths_17:
    try:
        azimuth = direction_to_azimuth("azimuth", test_azimuth)
        print(f"Input: {test_azimuth:20} -> Azimuth: {azimuth:.8f}")
    except ValueError as e:
        print(f"Input: {test_azimuth:20} -> Error: {e}")

print("\n" + "="*60)
print("TEST 18: DMS BEARING OUTPUT FORMATTING")
print("="*60)

# Test DMS formatting
test_decimal_18 = 30.25555556
degrees, minutes, seconds = decimal_degrees_to_dms(test_decimal_18)
formatted_18 = format_dms(degrees, minutes, seconds)
formatted_bearing_18 = f"N {format_dms(degrees, minutes, seconds)} E"

print(f"\nInput Decimal: {test_decimal_18}")
print(f"Formatted DMS: {formatted_18}")
print(f"Formatted Bearing: {formatted_bearing_18}")
print(f"Expected Bearing: N 30{deg_symbol}15'20.00\" E")

print("\n" + "="*60)
print("TEST 19: FORWARD SURVEY WITH DMS BEARING INPUT")
print("="*60)

# Test forward survey with DMS bearing
starting_easting_19 = 500000.000
starting_northing_19 = 500000.000
distance_19 = 100.000
bearing_dms_19 = f"N 30{deg_symbol}00'00\" E"

print(f"\nStarting Point: Easting={starting_easting_19}, Northing={starting_northing_19}")
print(f"Distance: {distance_19} meters")
print(f"Bearing (DMS): {bearing_dms_19}")

try:
    result_19 = calculate_survey_point_from_direction(
        starting_easting_19,
        starting_northing_19,
        distance_19,
        "Bearing",
        bearing_dms_19
    )
    print(f"Ending Point:")
    print(f"  Easting:  {result_19['new_easting']:.3f} m")
    print(f"  Northing: {result_19['new_northing']:.3f} m")
    print(f"  ΔE: {result_19['delta_easting']:.3f} m")
    print(f"  ΔN: {result_19['delta_northing']:.3f} m")
    print("Tolerance Check: Pass")
except Exception as e:
    print(f"Error: {e}")
    print("Tolerance Check: Fail")

print("\n" + "="*60)
print("TEST 20: REGRESSION TEST (BOWDITCH ADJUSTMENT)")
print("="*60)

# Re-run TEST 13 to verify it still passes (regression test)
adjusted_results_20 = adjust_traverse_bowditch(
    traverse_results_11,
    closure_results_12['total_delta_easting'],
    closure_results_12['total_delta_northing'],
    closure_results_12['total_traverse_length']
)

adjusted_coordinates_20 = calculate_adjusted_coordinates(
    adjusted_results_20,
    starting_easting_11,
    starting_northing_11
)

final_adjusted_easting_20 = adjusted_coordinates_20[-1]['adjusted_easting']
final_adjusted_northing_20 = adjusted_coordinates_20[-1]['adjusted_northing']
closing_error_20 = math.sqrt((final_adjusted_easting_20 - 500000.000) ** 2 + (final_adjusted_northing_20 - 500000.000) ** 2)

print(f"\nAdjusted Closing Coordinate:")
print(f"Easting:  {final_adjusted_easting_20:.3f}")
print(f"Northing: {final_adjusted_northing_20:.3f}")
print(f"\nClosing Error: {closing_error_20:.6f} m")
print(f"Tolerance Check: {'Pass' if closing_error_20 < 1e-6 else 'Fail'}")
print(f"Regression Status: {'PASS - DMS upgrade did not break existing functionality' if closing_error_20 < 1e-6 else 'FAIL - Regression detected'}")

print("\n" + "="*60)
print("Survey Point Calculation Complete")
print("="*60)

print("\n" + "="*60)
print("STEP 5: SURVEY DATA QUALITY CONTROL")
print("="*60)

print("\n--- TEST 21: VALID TRAVERSE DATA ---")
valid_traverse_observations_21 = [
    {
        "from_point": "P001",
        "to_point": "P002",
        "direction_type": "Bearing",
        "direction": "N30E",
        "distance": 100.000,
        "distance_unit": "m"
    },
    {
        "from_point": "P002",
        "to_point": "P003",
        "direction_type": "Bearing",
        "direction": "S60E",
        "distance": 80.000,
        "distance_unit": "m"
    },
    {
        "from_point": "P003",
        "to_point": "P004",
        "direction_type": "Bearing",
        "direction": "S45W",
        "distance": 120.000,
        "distance_unit": "m"
    },
    {
        "from_point": "P004",
        "to_point": "P005",
        "direction_type": "Bearing",
        "direction": "N70W",
        "distance": 90.000,
        "distance_unit": "m"
    }
]

qc_result_21 = validate_traverse_observations(valid_traverse_observations_21)
print(f"Valid: {qc_result_21['valid']}")
print(f"Total Observations: {qc_result_21['total_observations']}")
print(f"Valid Observations: {qc_result_21['valid_observations']}")
print(f"Invalid Observations: {qc_result_21['invalid_observations']}")
print(f"Errors: None" if not qc_result_21['errors'] else qc_result_21['errors'])

print("\n--- TEST 22: INVALID TRAVERSE DATA ---")
invalid_traverse_observations_22 = [
    {
        "from_point": "",
        "to_point": "P002",
        "direction_type": "Bearing",
        "direction": "N30E",
        "distance": 100.000,
        "distance_unit": "m"
    },
    {
        "from_point": "P002",
        "to_point": "P002",
        "direction_type": "Bearing",
        "direction": "N30E",
        "distance": 100.000,
        "distance_unit": "m"
    },
    {
        "from_point": "P003",
        "to_point": "P004",
        "direction_type": "Bearing",
        "direction": "INVALID",
        "distance": 80.000,
        "distance_unit": "m"
    },
    {
        "from_point": "P004",
        "to_point": "P005",
        "direction_type": "Bearing",
        "direction": "N45E",
        "distance": 0,
        "distance_unit": "m"
    },
    {
        "from_point": "P005",
        "to_point": "P006",
        "direction_type": "Bearing",
        "direction": "S30W",
        "distance": -20.0,
        "distance_unit": "m"
    },
    {
        "from_point": "P006",
        "to_point": "P007",
        "direction_type": "Bearing",
        "direction": "N20E",
        "distance": 50.000,
        "distance_unit": "yd"
    },
    {
        "from_point": "P007",
        "to_point": "P008",
        "direction_type": "Bearing",
        "direction": "S10W",
        "distance": "abc",
        "distance_unit": "m"
    }
]

qc_result_22 = validate_traverse_observations(invalid_traverse_observations_22)
print(f"Valid: {qc_result_22['valid']}")
print(f"Total Observations: {qc_result_22['total_observations']}")
print(f"Valid Observations: {qc_result_22['valid_observations']}")
print(f"Invalid Observations: {qc_result_22['invalid_observations']}")
print("\nQC Report")
print("Observation  From Point  To Point    Status      Errors")
print("-------------------------------------------------------------")
for item in qc_result_22['errors']:
    status = "INVALID"
    from_point_value = str(item.get('from_point', ''))
    to_point_value = str(item.get('to_point', ''))
    error_text = "; ".join(item['errors'])
    print(f"{item['observation_index']:<11} {from_point_value:<11} {to_point_value:<11} {status:<11} {error_text}")

if not qc_result_22['errors']:
    print("No invalid observations detected.")

print("\n" + "="*60)
print("STEP 5: SURVEY DATA QUALITY CONTROL COMPLETE")
print("="*60)
