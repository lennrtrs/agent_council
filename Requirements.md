## Main idea

In this project, a multi agent system should be used to behave like a private advice council for all types of problems and decisions someone could have. 
Inspiration was the council of jedi from star wars, which provides deep wisdom.

Additionally, to make the advice council members come to a conclusion, there should be an external moderation. For this, several known moderators should be selectable. 

## User stories for POC
As a user, I want to be able to come to a webpage, select an appropriate council known from media and fiction (e.g. Council of Jedi, Elronds council, German government, ...) and ask them about an arbitrary problem which I am facing. 

As a user, I want to select a moderator to bring the council to a decision.

As a user, I want to be able to see the full conversation between the different council members. 

As a user, I would like to see a real chat between the different council members, ideally with profile images of the people.

As a service provider, I want to be able to easily add new personas to select for a council.

## Requirements for POC


### Backend functionality: 

The different agents impersonating council members shall be spawned with different system prompts.

As a backend for LLM calls, a selectable model from openrouter shall be used. 

Only the selected moderator shall have the power to define the next speaker, based on the progress of the conversation. 

Only the moderator shall provide the decision to the user. It starts and ends each conversation. 

The maximum number of LLM calls shall be set as a parameter.

After the maximum number of LLM calls is reached, an answer should be provided. 

An appropriate and production-ready agentic framework should be used to orchestrate the different.

An appropriate monitoring framework shall be used to track and store all parts of the conversation.

The backend shall be implemented in python

### Frontend

A clean and intuitive frontend shall be developed as a webapp.

The functionality and logic should not be part of the frontend.

### infrastructure

Open source technologies for backend, frontend and necessary databases shall be used.

## Plan

For PoC phase, the described requirements should be fulfilled. Features like authentication, user database, pricing, billing are not in the focus of the PoC implementation.
