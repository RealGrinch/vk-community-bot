"""Lead-form finite states."""

from vkbottle import BaseStateGroup


class LeadForm(BaseStateGroup):
    NAME = "lead_name"
    PHONE = "lead_phone"
    SERVICE = "lead_service"
    COMMENT = "lead_comment"
    CONFIRM = "lead_confirm"
