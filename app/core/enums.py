from enum import StrEnum


class UserRole(StrEnum):
    ADMIN = "ADMIN"
    AGENT = "AGENT"
    MARKETING_MANAGER = "MARKETING_MANAGER"


class LeadStatus(StrEnum):
    NEW = "NEW"
    CONTACTED = "CONTACTED"
    QUALIFIED = "QUALIFIED"
    HOT = "HOT"
    WARM = "WARM"
    COLD = "COLD"
    SITE_VISIT_SCHEDULED = "SITE_VISIT_SCHEDULED"
    SITE_VISIT_COMPLETED = "SITE_VISIT_COMPLETED"
    LOST = "LOST"
    CONVERTED = "CONVERTED"


class LeadSource(StrEnum):
    FACEBOOK = "FACEBOOK"
    INSTAGRAM = "INSTAGRAM"
    GOOGLE = "GOOGLE"
    WEBSITE = "WEBSITE"
    HOUSING = "HOUSING"
    MAGICBRICKS = "MAGICBRICKS"
    ACRES99 = "ACRES99"
    CSV = "CSV"
    MANUAL = "MANUAL"


class AICategory(StrEnum):
    HOT = "HOT"
    WARM = "WARM"
    COLD = "COLD"


class MessageDirection(StrEnum):
    INBOUND = "INBOUND"
    OUTBOUND = "OUTBOUND"


class MessageChannel(StrEnum):
    WHATSAPP = "WHATSAPP"


class SiteVisitStatus(StrEnum):
    SCHEDULED = "SCHEDULED"
    CONFIRMED = "CONFIRMED"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"
    NO_SHOW = "NO_SHOW"


class FollowUpStatus(StrEnum):
    PENDING = "PENDING"
    SENT = "SENT"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

