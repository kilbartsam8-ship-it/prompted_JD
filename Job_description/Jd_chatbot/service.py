from Job_description.Jd_chatbot.models import ChatState, JdData
from Job_description.Jd_chatbot.prompt_builder import JdPromptBuilder
from Job_description.Jd_chatbot.state_store.base import StateStore
from Job_description.Jd_chatbot.sanitizer import InputSanitizer
from Job_description.Jd_chatbot.llm_schema import ChatQuestionOutput, ChatValidationOutput
from Job_description.core.interfaces import LLMClient

class JdChatbotService:
    def __init__(
            self,
            store: StateStore,
            llm: LLMClient,
            sanitizer: InputSanitizer,
    ):
        self.store = store
        self.llm = llm
        self.sanitizer = sanitizer

    def start_or_resume_chat(
            self,
            user_id: str,
            jd_json: dict,
            missing_fields: list[str]
    ) -> ChatState:
        
        state = self.store.get(user_id)
        if state:
            return state
        
        state = ChatState(
            user_id=user_id,
            jd_data=JdData(jd_json),
            pending_fields=missing_fields,
        )
        self.store.save(state)
        return state
    
    async def next_question(self, state: ChatState) -> str | None:
        if not state.pending_fields:
            state.completed = True
            self.store.save(state)
            return None
        
        field = state.pending_fields[0]
        state.current_field = field
        self.store.save(state)

        prompt = JdPromptBuilder.question_for_field(
            field, state.Jd_data.data
        )
        raw = await self.llm.generate(prompt)
        return ChatQuestionOutput.parse_raw_text(raw).question
    

    async def handle_user_input(
            self,
            state: ChatState,
            user_input: str
    ) -> dict | str:
        if not state.current_field:
            return {
                "status": "error",
                "message": "No active field to update. Please request the next question.",
            }
        
        is_clean, sanitized = self.sanitizer.sanitize(user_input)
        if not is_clean:
            return {"status": "error", "message": sanitized}

        field = state.current_field
        
        if sanitized.lower() == "skip":
            state.Jd_data.data[field] = None

        else:
            validate_prompt = JdPromptBuilder.validate_answer(
                field, sanitized
            )
            verdict_raw = await self.llm.generate(validate_prompt)
            verdict = ChatValidationOutput.parse_raw_text(verdict_raw)

            if verdict.verdict != "YES":
                raw = await self.llm.generate(
                    JdPromptBuilder.reask_question(field)
                )
                return {
                    "status": "invalid",
                    "field": field,
                    "question": ChatQuestionOutput.parse_raw_text(raw).question,
                }
            
            state.Jd_data.data[field] = sanitized

        
        state.pending_fields.pop(0)
        state.current_field = None

        if not state.pending_fields:
            state.completed = True

        self.store.save(state)

        if state.completed:
            return {
                "status": "completed",
                "field": field,
                "resume": state.Jd_data.data
            }
        
        return {"status": "next", "field": field}
