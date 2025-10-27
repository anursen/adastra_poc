from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, date
import uvicorn

# Create FastAPI app instance
app = FastAPI(title="Restaurant Menu API", version="2.0.0")

# Import and include talk time router after app creation
try:
    from .talk_time_api import talk_time_router
    app.include_router(talk_time_router)
except ImportError:
    # If import fails, create a minimal talk time endpoint
    from fastapi import APIRouter
    
    talk_time_router = APIRouter(prefix="/talk-time", tags=["Talk Time"])
    
    @talk_time_router.get("/status")
    async def get_talk_time_status():
        """Simple talk time status endpoint."""
        return {
            "talk_time_seconds": 0,
            "talk_time_minutes": 0.0,
            "threshold_minutes": 5,
            "time_remaining_minutes": 5.0,
            "is_approaching_limit": False,
            "is_over_limit": False,
            "conversation_started": False
        }
    
    app.include_router(talk_time_router)

# Pydantic models for data validation
class MenuItem(BaseModel):
    id: int
    name: str
    description: str
    price: float
    category: str
    available: bool = True

class MenuResponse(BaseModel):
    items: List[MenuItem]
    total_items: int

class RestaurantContact(BaseModel):
    phone: str
    email: str
    website: Optional[str] = None

class RestaurantAddress(BaseModel):
    street: str
    city: str
    state: str
    zip_code: str
    country: str = "USA"

class RestaurantHours(BaseModel):
    monday: str
    tuesday: str
    wednesday: str
    thursday: str
    friday: str
    saturday: str
    sunday: str

class RestaurantMetadata(BaseModel):
    id: int
    name: str
    description: str
    cuisine_type: str
    address: RestaurantAddress
    contact: RestaurantContact
    hours: RestaurantHours
    capacity: int
    rating: float = Field(ge=0, le=5)
    established_year: int
    features: List[str]
    social_media: Dict[str, str]

class Campaign(BaseModel):
    id: int
    name: str
    description: str
    discount_percentage: float = Field(ge=0, le=100)
    start_date: date
    end_date: date
    applicable_categories: List[str]
    applicable_items: Optional[List[int]] = None
    min_order_amount: Optional[float] = None
    max_discount_amount: Optional[float] = None
    is_active: bool = True
    campaign_type: str  # "percentage", "fixed_amount", "buy_one_get_one"
    usage_limit: Optional[int] = None
    current_usage: int = 0

class CampaignResponse(BaseModel):
    campaigns: List[Campaign]
    total_campaigns: int

class RestaurantMetadataResponse(BaseModel):
    restaurant: RestaurantMetadata

class DeliveryZone(BaseModel):
    id: int
    name: str
    description: str
    zip_codes: List[str]
    cities: List[str]
    delivery_fee: float
    minimum_order: float
    estimated_delivery_time: str  # e.g., "30-45 minutes"
    is_active: bool = True

class ServingArea(BaseModel):
    id: int
    area_name: str
    area_type: str  # "delivery", "pickup", "both"
    zones: List[DeliveryZone]
    max_distance_miles: Optional[float] = None
    service_hours: Dict[str, str]  # day -> hours mapping
    is_active: bool = True

class ServingAreasResponse(BaseModel):
    serving_areas: List[ServingArea]
    total_areas: int

class DeliveryCheckRequest(BaseModel):
    zip_code: Optional[str] = None
    city: Optional[str] = None
    address: Optional[str] = None

class DeliveryCheckResponse(BaseModel):
    can_deliver: bool
    can_pickup: bool
    delivery_fee: Optional[float] = None
    minimum_order: Optional[float] = None
    estimated_delivery_time: Optional[str] = None
    nearest_zone: Optional[str] = None
    message: str

# Sample menu data
MENU_DATA = [
    MenuItem(
        id=1,
        name="Margherita Pizza",
        description="Classic pizza with tomato sauce, mozzarella, and fresh basil",
        price=12.99,
        category="Pizza"
    ),
    MenuItem(
        id=2,
        name="Caesar Salad",
        description="Romaine lettuce with Caesar dressing, croutons, and parmesan",
        price=8.99,
        category="Salad"
    ),
    MenuItem(
        id=3,
        name="Grilled Salmon",
        description="Fresh Atlantic salmon with lemon butter sauce",
        price=18.99,
        category="Main Course"
    ),
    MenuItem(
        id=4,
        name="Chocolate Cake",
        description="Rich chocolate cake with vanilla ice cream",
        price=6.99,
        category="Dessert"
    ),
    MenuItem(
        id=5,
        name="Cappuccino",
        description="Espresso with steamed milk and foam",
        price=4.50,
        category="Beverage"
    ),
    MenuItem(
        id=6,
        name="Beef Burger",
        description="Juicy beef patty with lettuce, tomato, and cheese",
        price=14.99,
        category="Main Course"
    ),
    MenuItem(
        id=7,
        name="Bruschetta",
        description="Grilled bread topped with fresh tomatoes, garlic, and basil",
        price=6.99,
        category="Appetizer"
    ),
    MenuItem(
        id=8,
        name="Mozzarella Sticks",
        description="Crispy breaded mozzarella with marinara sauce",
        price=7.99,
        category="Appetizer"
    ),
    MenuItem(
        id=9,
        name="Red Wine",
        description="House red wine by the glass",
        price=8.00,
        category="Beverage"
    ),
    MenuItem(
        id=10,
        name="Tiramisu",
        description="Traditional Italian dessert with coffee and mascarpone",
        price=7.99,
        category="Dessert"
    )
]

# Sample restaurant metadata
RESTAURANT_DATA = RestaurantMetadata(
    id=1,
    name="Bella Vista Restaurant",
    description="An authentic Italian restaurant offering traditional cuisine with a modern twist. Our chefs use only the freshest ingredients to create memorable dining experiences.",
    cuisine_type="Italian",
    address=RestaurantAddress(
        street="123 Main Street",
        city="San Francisco",
        state="CA",
        zip_code="94102",
        country="USA"
    ),
    contact=RestaurantContact(
        phone="+1-555-123-4567",
        email="info@bellavista.com",
        website="https://www.bellavista.com"
    ),
    hours=RestaurantHours(
        monday="11:00 AM - 10:00 PM",
        tuesday="11:00 AM - 10:00 PM",
        wednesday="11:00 AM - 10:00 PM",
        thursday="11:00 AM - 10:00 PM",
        friday="11:00 AM - 11:00 PM",
        saturday="10:00 AM - 11:00 PM",
        sunday="10:00 AM - 9:00 PM"
    ),
    capacity=120,
    rating=4.6,
    established_year=2010,
    features=[
        "Outdoor Seating",
        "Private Dining Room",
        "Wine Bar",
        "Live Music",
        "Vegan Options",
        "Gluten-Free Menu",
        "Takeout Available",
        "Delivery Available"
    ],
    social_media={
        "facebook": "https://facebook.com/bellavista",
        "instagram": "@bellavista_restaurant",
        "twitter": "@bellavista_sf"
    }
)

# Sample campaign data
CAMPAIGN_DATA = [
    Campaign(
        id=1,
        name="Happy Hour Special",
        description="50% off on all beverages and appetizers during happy hour",
        discount_percentage=50.0,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        applicable_categories=["Beverage", "Appetizer"],
        min_order_amount=10.0,
        max_discount_amount=25.0,
        is_active=True,
        campaign_type="percentage",
        usage_limit=1000,
        current_usage=245
    ),
    Campaign(
        id=2,
        name="Pizza Monday",
        description="Buy one pizza, get the second one 30% off",
        discount_percentage=30.0,
        start_date=date(2024, 1, 1),
        end_date=date(2024, 12, 31),
        applicable_categories=["Pizza"],
        min_order_amount=None,
        max_discount_amount=None,
        is_active=True,
        campaign_type="buy_one_get_one",
        usage_limit=None,
        current_usage=89
    ),
    Campaign(
        id=3,
        name="Valentine's Special",
        description="Romantic dinner for two with complimentary dessert",
        discount_percentage=15.0,
        start_date=date(2024, 2, 10),
        end_date=date(2024, 2, 18),
        applicable_categories=["Main Course", "Dessert"],
        applicable_items=[3, 4],  # Salmon and Chocolate Cake
        min_order_amount=40.0,
        max_discount_amount=20.0,
        is_active=False,
        campaign_type="percentage",
        usage_limit=100,
        current_usage=87
    ),
    Campaign(
        id=4,
        name="Summer Fresh Salads",
        description="20% off all fresh salads during summer season",
        discount_percentage=20.0,
        start_date=date(2024, 6, 1),
        end_date=date(2024, 8, 31),
        applicable_categories=["Salad"],
        min_order_amount=None,
        max_discount_amount=10.0,
        is_active=True,
        campaign_type="percentage",
        usage_limit=500,
        current_usage=156
    )
]

# Sample serving areas data
SERVING_AREAS_DATA = [
    ServingArea(
        id=1,
        area_name="San Francisco Downtown",
        area_type="both",
        zones=[
            DeliveryZone(
                id=1,
                name="Downtown Core",
                description="Financial District, Union Square, SOMA",
                zip_codes=["94102", "94103", "94104", "94105", "94108"],
                cities=["San Francisco"],
                delivery_fee=3.99,
                minimum_order=25.00,
                estimated_delivery_time="20-35 minutes",
                is_active=True
            ),
            DeliveryZone(
                id=2,
                name="Chinatown & North Beach",
                description="Chinatown, North Beach, Russian Hill",
                zip_codes=["94108", "94109", "94133"],
                cities=["San Francisco"],
                delivery_fee=4.99,
                minimum_order=30.00,
                estimated_delivery_time="25-40 minutes",
                is_active=True
            )
        ],
        max_distance_miles=5.0,
        service_hours={
            "monday": "11:00 AM - 10:00 PM",
            "tuesday": "11:00 AM - 10:00 PM",
            "wednesday": "11:00 AM - 10:00 PM",
            "thursday": "11:00 AM - 10:00 PM",
            "friday": "11:00 AM - 11:00 PM",
            "saturday": "10:00 AM - 11:00 PM",
            "sunday": "10:00 AM - 9:00 PM"
        },
        is_active=True
    ),
    ServingArea(
        id=2,
        area_name="Bay Area Extended",
        area_type="delivery",
        zones=[
            DeliveryZone(
                id=3,
                name="Oakland",
                description="Downtown Oakland, Lake Merritt",
                zip_codes=["94601", "94602", "94606", "94607", "94612"],
                cities=["Oakland"],
                delivery_fee=6.99,
                minimum_order=40.00,
                estimated_delivery_time="35-50 minutes",
                is_active=True
            ),
            DeliveryZone(
                id=4,
                name="Berkeley",
                description="UC Berkeley area, Downtown Berkeley",
                zip_codes=["94702", "94703", "94704", "94705"],
                cities=["Berkeley"],
                delivery_fee=7.99,
                minimum_order=45.00,
                estimated_delivery_time="40-55 minutes",
                is_active=True
            ),
            DeliveryZone(
                id=5,
                name="South Bay",
                description="Palo Alto, Mountain View, Sunnyvale",
                zip_codes=["94301", "94302", "94041", "94043", "94085", "94086"],
                cities=["Palo Alto", "Mountain View", "Sunnyvale"],
                delivery_fee=9.99,
                minimum_order=50.00,
                estimated_delivery_time="45-60 minutes",
                is_active=True
            )
        ],
        max_distance_miles=25.0,
        service_hours={
            "monday": "12:00 PM - 9:00 PM",
            "tuesday": "12:00 PM - 9:00 PM",
            "wednesday": "12:00 PM - 9:00 PM",
            "thursday": "12:00 PM - 9:00 PM",
            "friday": "12:00 PM - 10:00 PM",
            "saturday": "11:00 AM - 10:00 PM",
            "sunday": "12:00 PM - 8:00 PM"
        },
        is_active=True
    ),
    ServingArea(
        id=3,
        area_name="Pickup Only Zone",
        area_type="pickup",
        zones=[
            DeliveryZone(
                id=6,
                name="Pickup Location",
                description="Restaurant pickup only",
                zip_codes=["94102"],
                cities=["San Francisco"],
                delivery_fee=0.0,
                minimum_order=15.00,
                estimated_delivery_time="15-20 minutes",
                is_active=True
            )
        ],
        max_distance_miles=None,
        service_hours={
            "monday": "11:00 AM - 10:00 PM",
            "tuesday": "11:00 AM - 10:00 PM",
            "wednesday": "11:00 AM - 10:00 PM",
            "thursday": "11:00 AM - 10:00 PM",
            "friday": "11:00 AM - 11:00 PM",
            "saturday": "10:00 AM - 11:00 PM",
            "sunday": "10:00 AM - 9:00 PM"
        },
        is_active=True
    )
]

# API Endpoints

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to the Restaurant Menu API",
        "version": "2.1.0",
        "endpoints": {
            "/menu": "Get all menu items",
            "/menu/{item_id}": "Get specific menu item",
            "/menu/category/{category}": "Get items by category",
            "/categories": "Get all menu categories",
            "/restaurant": "Get restaurant metadata",
            "/campaigns": "Get all campaigns",
            "/campaigns/{campaign_id}": "Get specific campaign",
            "/campaigns/active": "Get active campaigns",
            "/campaigns/category/{category}": "Get campaigns by menu category",
            "/serving-areas": "Get all serving areas",
            "/serving-areas/{area_id}": "Get specific serving area",
            "/serving-areas/check": "Check delivery availability for location",
            "/delivery-zones": "Get all delivery zones"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Menu API is running"}

@app.get("/menu", response_model=MenuResponse)
async def get_menu(category: Optional[str] = None, available_only: bool = True):
    """
    Get all menu items or filter by category
    
    Args:
        category: Filter by category (optional)
        available_only: Only return available items (default: True)
    
    Returns:
        MenuResponse with list of menu items
    """
    items = MENU_DATA.copy()
    
    # Filter by availability
    if available_only:
        items = [item for item in items if item.available]
    
    # Filter by category if specified
    if category:
        items = [item for item in items if item.category.lower() == category.lower()]
        if not items:
            raise HTTPException(status_code=404, detail=f"No items found in category: {category}")
    
    return MenuResponse(items=items, total_items=len(items))

@app.get("/menu/{item_id}", response_model=MenuItem)
async def get_menu_item(item_id: int):
    """
    Get a specific menu item by ID
    
    Args:
        item_id: The ID of the menu item
        
    Returns:
        MenuItem object
    """
    for item in MENU_DATA:
        if item.id == item_id:
            if not item.available:
                raise HTTPException(status_code=404, detail="Menu item not available")
            return item
    
    raise HTTPException(status_code=404, detail="Menu item not found")

@app.get("/menu/category/{category}", response_model=MenuResponse)
async def get_menu_by_category(category: str):
    """
    Get all menu items in a specific category
    
    Args:
        category: The category name
        
    Returns:
        MenuResponse with filtered items
    """
    items = [item for item in MENU_DATA if item.category.lower() == category.lower() and item.available]
    
    if not items:
        raise HTTPException(status_code=404, detail=f"No items found in category: {category}")
    
    return MenuResponse(items=items, total_items=len(items))

@app.get("/categories")
async def get_categories():
    """Get all available categories"""
    categories = list(set(item.category for item in MENU_DATA if item.available))
    return {"categories": sorted(categories)}

# Restaurant Metadata Endpoints

@app.get("/restaurant", response_model=RestaurantMetadataResponse)
async def get_restaurant_metadata():
    """
    Get restaurant metadata including contact info, hours, and details
    
    Returns:
        RestaurantMetadataResponse with complete restaurant information
    """
    return RestaurantMetadataResponse(restaurant=RESTAURANT_DATA)

# Campaign Endpoints

@app.get("/campaigns", response_model=CampaignResponse)
async def get_campaigns(active_only: bool = False, category: Optional[str] = None):
    """
    Get all campaigns or filter by status/category
    
    Args:
        active_only: Only return active campaigns (default: False)
        category: Filter by menu category (optional)
        
    Returns:
        CampaignResponse with list of campaigns
    """
    campaigns = CAMPAIGN_DATA.copy()
    
    # Filter by active status
    if active_only:
        campaigns = [campaign for campaign in campaigns if campaign.is_active]
    
    # Filter by category if specified
    if category:
        campaigns = [
            campaign for campaign in campaigns 
            if category.lower() in [cat.lower() for cat in campaign.applicable_categories]
        ]
        if not campaigns:
            raise HTTPException(status_code=404, detail=f"No campaigns found for category: {category}")
    
    return CampaignResponse(campaigns=campaigns, total_campaigns=len(campaigns))

@app.get("/campaigns/active", response_model=CampaignResponse)
async def get_active_campaigns():
    """
    Get all currently active campaigns
    
    Returns:
        CampaignResponse with active campaigns only
    """
    active_campaigns = [campaign for campaign in CAMPAIGN_DATA if campaign.is_active]
    return CampaignResponse(campaigns=active_campaigns, total_campaigns=len(active_campaigns))

@app.get("/campaigns/{campaign_id}", response_model=Campaign)
async def get_campaign(campaign_id: int):
    """
    Get a specific campaign by ID
    
    Args:
        campaign_id: The ID of the campaign
        
    Returns:
        Campaign object
    """
    for campaign in CAMPAIGN_DATA:
        if campaign.id == campaign_id:
            return campaign
    
    raise HTTPException(status_code=404, detail="Campaign not found")

@app.get("/campaigns/category/{category}", response_model=CampaignResponse)
async def get_campaigns_by_category(category: str):
    """
    Get all campaigns applicable to a specific menu category
    
    Args:
        category: The menu category name
        
    Returns:
        CampaignResponse with filtered campaigns
    """
    campaigns = [
        campaign for campaign in CAMPAIGN_DATA 
        if category.lower() in [cat.lower() for cat in campaign.applicable_categories]
        and campaign.is_active
    ]
    
    if not campaigns:
        raise HTTPException(status_code=404, detail=f"No active campaigns found for category: {category}")
    
    return CampaignResponse(campaigns=campaigns, total_campaigns=len(campaigns))

@app.get("/campaigns/item/{item_id}")
async def get_campaigns_for_item(item_id: int):
    """
    Get all campaigns applicable to a specific menu item
    
    Args:
        item_id: The menu item ID
        
    Returns:
        List of applicable campaigns
    """
    # First, find the item to get its category
    item = None
    for menu_item in MENU_DATA:
        if menu_item.id == item_id:
            item = menu_item
            break
    
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    
    applicable_campaigns = []
    for campaign in CAMPAIGN_DATA:
        if not campaign.is_active:
            continue
            
        # Check if campaign applies to this item's category
        if item.category in campaign.applicable_categories:
            applicable_campaigns.append(campaign)
            continue
        
        # Check if campaign specifically applies to this item
        if campaign.applicable_items:
            try:
                if item_id in campaign.applicable_items:
                    applicable_campaigns.append(campaign)
            except TypeError:
                # Handle case where applicable_items is not iterable
                pass
    
    return {
        "item_id": item_id,
        "item_name": item.name,
        "applicable_campaigns": applicable_campaigns,
        "total_campaigns": len(applicable_campaigns)
    }

# Serving Areas Endpoints

@app.get("/serving-areas", response_model=ServingAreasResponse)
async def get_serving_areas(active_only: bool = True, area_type: Optional[str] = None):
    """
    Get all serving areas or filter by status/type
    
    Args:
        active_only: Only return active serving areas (default: True)
        area_type: Filter by area type: "delivery", "pickup", "both" (optional)
        
    Returns:
        ServingAreasResponse with list of serving areas
    """
    areas = SERVING_AREAS_DATA.copy()
    
    # Filter by active status
    if active_only:
        areas = [area for area in areas if area.is_active]
    
    # Filter by area type if specified
    if area_type:
        areas = [area for area in areas if area.area_type == area_type]
        if not areas:
            raise HTTPException(status_code=404, detail=f"No serving areas found for type: {area_type}")
    
    return ServingAreasResponse(serving_areas=areas, total_areas=len(areas))

@app.get("/serving-areas/{area_id}", response_model=ServingArea)
async def get_serving_area(area_id: int):
    """
    Get a specific serving area by ID
    
    Args:
        area_id: The ID of the serving area
        
    Returns:
        ServingArea object
    """
    for area in SERVING_AREAS_DATA:
        if area.id == area_id:
            if not area.is_active:
                raise HTTPException(status_code=404, detail="Serving area not active")
            return area
    
    raise HTTPException(status_code=404, detail="Serving area not found")

@app.post("/serving-areas/check", response_model=DeliveryCheckResponse)
async def check_delivery_availability(request: DeliveryCheckRequest):
    """
    Check delivery/pickup availability for a given location
    
    Args:
        request: Location information (zip_code, city, or address)
        
    Returns:
        DeliveryCheckResponse with availability and service details
    """
    can_deliver = False
    can_pickup = False
    delivery_fee = None
    minimum_order = None
    estimated_delivery_time = None
    nearest_zone = None
    message = "Location not served"
    
    # Check if any zone serves this location
    for area in SERVING_AREAS_DATA:
        if not area.is_active:
            continue
            
        for zone in area.zones:
            if not zone.is_active:
                continue
                
            # Check by zip code
            if request.zip_code and request.zip_code in zone.zip_codes:
                if area.area_type in ["delivery", "both"]:
                    can_deliver = True
                    delivery_fee = zone.delivery_fee
                    minimum_order = zone.minimum_order
                    estimated_delivery_time = zone.estimated_delivery_time
                
                if area.area_type in ["pickup", "both"]:
                    can_pickup = True
                
                nearest_zone = zone.name
                break
            
            # Check by city
            elif request.city and request.city.lower() in [city.lower() for city in zone.cities]:
                if area.area_type in ["delivery", "both"]:
                    can_deliver = True
                    delivery_fee = zone.delivery_fee
                    minimum_order = zone.minimum_order
                    estimated_delivery_time = zone.estimated_delivery_time
                
                if area.area_type in ["pickup", "both"]:
                    can_pickup = True
                
                nearest_zone = zone.name
                break
        
        if can_deliver or can_pickup:
            break
    
    # Set appropriate message
    if can_deliver and can_pickup:
        message = f"Both delivery and pickup available in {nearest_zone}"
    elif can_deliver:
        message = f"Delivery available in {nearest_zone} (${delivery_fee} delivery fee, ${minimum_order} minimum)"
    elif can_pickup:
        message = f"Pickup available in {nearest_zone}"
    else:
        message = "Sorry, we don't currently serve this location"
    
    return DeliveryCheckResponse(
        can_deliver=can_deliver,
        can_pickup=can_pickup,
        delivery_fee=delivery_fee,
        minimum_order=minimum_order,
        estimated_delivery_time=estimated_delivery_time,
        nearest_zone=nearest_zone,
        message=message
    )

@app.get("/delivery-zones")
async def get_delivery_zones(active_only: bool = True):
    """
    Get all delivery zones across all serving areas
    
    Args:
        active_only: Only return active zones (default: True)
        
    Returns:
        List of all delivery zones
    """
    all_zones = []
    
    for area in SERVING_AREAS_DATA:
        if active_only and not area.is_active:
            continue
            
        for zone in area.zones:
            if active_only and not zone.is_active:
                continue
                
            zone_data = zone.dict()
            zone_data["area_name"] = area.area_name
            zone_data["area_type"] = area.area_type
            all_zones.append(zone_data)
    
    return {
        "zones": all_zones,
        "total_zones": len(all_zones)
    }

if __name__ == "__main__":
    # Run the server
    uvicorn.run(app, host="0.0.0.0", port=8000)