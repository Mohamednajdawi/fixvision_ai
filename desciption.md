Check the skills
I want to create an Web app, and will work on phones
use openapi cantraxt between frontend and backend 
litellm sould be used 
check the prompt skill to configure it right
always use SOLID principles 
everything should be configural using yaml or .env
pydantic settings 

the goal is to create a FixVision AI app
user add image and chat and AI finds, and llm output Dianosis, Risk (if the user can do it byhim self enum easy, medium risk and high risk need technitions )



Backend 
3 phases 

first phase the chat phase 
user and AI will discuss the problem until the LLM Agent decide it have enoiugh info
should be no longer than 4 messages
user can add images of the problem 
and llm will analysis the input text and images 
use a pydantic strucutre output 
model use gpt-5.4-2026-03-05
once the llm is finish a status to the forntned with done (progress or done) wil send

second phase the 
the llm shows in nice way 
2-3 sentnce issue and overall solaution 
tools need and product needed (the llm will have a tool to query a mongodb)

the forned end will recireve the neseasy tools and products 
with info from the db of tool name iamge, price, quanility needed 
and differenant between products like scrwes vs tools as drill for example 

thrid phase the solutaition (step by step)
llm will generate a step by step soluation as

{step one title, desciptions, [iamge prmpt] , step two title, desciptions, [iamge prmpt] , }
then this iamge prompt will send to onether llm 
Nano Banana 2: The Gemini 3.1 Flash Image Preview model (gemini-3.1-flash-image-preview). This model serves as the high-efficiency counterpart to Gemini 3 Pro Image, optimized for speed and high-volume developer use cases.

and then send to the frontend 
the steps of soluation 

