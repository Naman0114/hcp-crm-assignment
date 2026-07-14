import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, TypedDict

from langgraph.graph import END, StateGraph


class AgentState(TypedDict, total=False):
    message: str
    tools_used: List[str]
    updated_fields: Dict[str, Any]
    response: str


class SalesAgent:
    def __init__(self):
        self.tools = [
            "log_interaction",
            "edit_interaction",
            "schedule_follow_up",
            "draft_summary",
            "recommend_next_step",
        ]
        self.graph = self._build_graph()

    def _build_graph(self):
        workflow = StateGraph(AgentState)

        workflow.add_node("classify", self._classify_message)
        workflow.add_node("execute_tools", self._execute_tools)
        workflow.add_node("finalize", self._finalize_response)

        workflow.set_entry_point("classify")
        workflow.add_edge("classify", "execute_tools")
        workflow.add_edge("execute_tools", "finalize")
        workflow.add_edge("finalize", END)

        return workflow.compile()

    def _classify_message(self, state: AgentState) -> AgentState:
        message = state.get("message", "")
        lowered = message.lower()
        tools_used: List[str] = []

        if "log" in lowered or "interaction" in lowered:
            tools_used.append("log_interaction")
        if "edit" in lowered or "change" in lowered or "update" in lowered:
            tools_used.append("edit_interaction")
        if "follow" in lowered or "meeting" in lowered:
            tools_used.append("schedule_follow_up")
        if "summary" in lowered or "brief" in lowered:
            tools_used.append("draft_summary")
        if "next step" in lowered or "recommend" in lowered or "plan" in lowered:
            tools_used.append("recommend_next_step")

        if not tools_used:
            tools_used = ["log_interaction", "recommend_next_step"]

        state["tools_used"] = tools_used
        return state

    def _execute_tools(self, state: AgentState) -> AgentState:
        message = state.get("message", "")
        tools_used = state.get("tools_used", [])
        updated_fields: Dict[str, Any] = {}

        if "log_interaction" in tools_used:
            updated_fields.update(self._parse_log_interaction(message))
        if "edit_interaction" in tools_used:
            updated_fields.update(self._parse_edit_interaction(message))
        if "schedule_follow_up" in tools_used:
            updated_fields.setdefault("next_step", "Schedule follow-up meeting")
        if "draft_summary" in tools_used:
            updated_fields.setdefault("topic_discussed", f"Summary requested: {message}")
        if "recommend_next_step" in tools_used:
            updated_fields.setdefault("next_step", "Recommend a tailored follow-up based on the interaction")

        state["updated_fields"] = updated_fields
        return state

    def _finalize_response(self, state: AgentState) -> AgentState:
        tools_used = state.get("tools_used", [])
        updated_fields = state.get("updated_fields", {})
        response = (
            f"Assistant used: {', '.join(tools_used)}. "
            f"The form has been populated with: {', '.join(updated_fields.keys()) or 'no fields'}"
        )
        state["response"] = response
        return state

    def _parse_log_interaction(self, message: str) -> Dict[str, Any]:
        fields: Dict[str, Any] = {}
        lowered = message.lower()

        name_match = re.search(r"\b(?:dr\.|doctor)\s*([a-z]+(?:\s+[a-z]+)*)", message, re.IGNORECASE)
        if name_match:
            name_value = name_match.group(1).strip().title()
            if name_value.lower().endswith((" on", " at", " with", " and")):
                name_value = re.sub(r"\s+(on|at|with|and)$", "", name_value, flags=re.IGNORECASE)
            fields["hcp_name"] = f"Dr. {name_value}" if "dr." in lowered else name_value
        else:
            fallback_match = re.search(r"for\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", message)
            if fallback_match:
                fields["hcp_name"] = fallback_match.group(1).strip()

        if "call" in lowered:
            fields["interaction_type"] = "Call"
        elif "meeting" in lowered:
            fields["interaction_type"] = "Meeting"
        elif "email" in lowered:
            fields["interaction_type"] = "Email"

        if "today" in lowered:
            fields["interaction_date"] = datetime.utcnow().strftime("%Y-%m-%d")
        elif "tomorrow" in lowered:
            fields["interaction_date"] = (datetime.utcnow() + timedelta(days=1)).strftime("%Y-%m-%d")
        else:
            date_match = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", message)
            if date_match:
                fields["interaction_date"] = date_match.group(1)

        time_match = re.search(r"\b(\d{1,2}:\d{2})\b", message)
        if time_match:
            fields["interaction_time"] = time_match.group(1)
        elif "morning" in lowered:
            fields["interaction_time"] = "09:00"
        elif "afternoon" in lowered:
            fields["interaction_time"] = "14:00"
        elif "evening" in lowered:
            fields["interaction_time"] = "18:00"

        attendees_match = re.search(r"with\s+(.+?)(?:and|,|\.)", message, re.IGNORECASE)
        if attendees_match:
            fields["attendees"] = attendees_match.group(1).strip()
        else:
            fields["attendees"] = "Sales team"

        topic_match = re.search(r"discuss(?:ed|ing)?\s+(.+)", message, re.IGNORECASE)
        if topic_match:
            fields["topic_discussed"] = topic_match.group(1).strip()
        else:
            fields["topic_discussed"] = message

        if "positive" in lowered:
            fields["notes"] = f"Positive sentiment captured from message: {message}"
        else:
            fields["notes"] = message

        fields["next_step"] = "Follow up next week" if "next week" in lowered else "Schedule a follow-up"
        return fields

    def _parse_edit_interaction(self, message: str) -> Dict[str, Any]:
        fields: Dict[str, Any] = {}
        lowered = message.lower()

        if "hcp name" in lowered or "name" in lowered:
            name_match = re.search(r"(?:name|hcp name)\s*(?:is|to)?\s*(dr\.?\s*[a-z]+(?:\s+[a-z]+)*)", message, re.IGNORECASE)
            if name_match:
                fields["hcp_name"] = name_match.group(1).strip().title()

        if "interaction type" in lowered:
            if "meeting" in lowered:
                fields["interaction_type"] = "Meeting"
            elif "email" in lowered:
                fields["interaction_type"] = "Email"
            elif "call" in lowered:
                fields["interaction_type"] = "Call"

        if "date" in lowered:
            date_match = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", message)
            if date_match:
                fields["interaction_date"] = date_match.group(1)

        if "time" in lowered:
            time_match = re.search(r"\b(\d{1,2}:\d{2})\b", message)
            if time_match:
                fields["interaction_time"] = time_match.group(1)

        if "attendees" in lowered:
            attendees_match = re.search(r"attendees\s*(?:is|to)?\s*(.+)", message, re.IGNORECASE)
            if attendees_match:
                fields["attendees"] = attendees_match.group(1).strip()

        if "topic" in lowered or "discuss" in lowered:
            topic_match = re.search(r"(?:topic|discuss(?:ed|ing)?)\s*(?:is|to)?\s*(.+)", message, re.IGNORECASE)
            if topic_match:
                fields["topic_discussed"] = topic_match.group(1).strip()

        if "notes" in lowered or "reimbursement" in lowered:
            fields["notes"] = message
        if "next step" in lowered or "follow up" in lowered:
            fields["next_step"] = "Updated follow-up plan"
        return fields

    def run(self, message: str) -> Dict[str, Any]:
        result = self.graph.invoke({"message": message})
        return {
            "response": result.get("response", "Assistant completed the request."),
            "tools_used": result.get("tools_used", self.tools),
            "updated_fields": result.get("updated_fields", {}),
        }
