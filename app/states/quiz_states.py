from aiogram.fsm.state import State, StatesGroup


class QuizStates(StatesGroup):
    answering = State()


class FeedbackStates(StatesGroup):
    waiting_for_text = State()


class AdminStates(StatesGroup):
    waiting_animal_code = State()
    waiting_animal_name = State()
    waiting_animal_description = State()
    waiting_animal_adoption_text = State()
    waiting_animal_traits = State()
    waiting_animal_photo = State()

    choosing_animal_to_edit = State()
    choosing_edit_field = State()
    waiting_new_photo = State()
    waiting_new_name = State()
    waiting_new_description = State()
    waiting_new_adoption_text = State()
    waiting_edit_traits = State()
    confirm_delete = State()

    viewing_feedback = State()
