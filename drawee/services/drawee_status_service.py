from drawee.models import Drawee


class DraweeStatusService:
    """Service for fetching drawee status"""
    
    def get_drawee_status(self, person):
        """Get drawee status for a person"""
        if not person:
            return {"is_drawee_created": False, "drawee_status": False}, None
        try:
            drawee = Drawee.objects.get(person=person)
            return {
                "is_drawee_created": True,
                "drawee_status": drawee.status
            }, drawee
        except Drawee.DoesNotExist:
            return {"is_drawee_created": False, "drawee_status": None}, None
