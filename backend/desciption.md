Check the skills
I want to create an Web app for scientist 
use openapi cantraxt between frontend and backend 
litellm sould be used 
check the prompt skill to configure it right
always use SOLID principles 
everything should be configural using yaml or .env
pydantic settings 

the goal is to create a Scientific Protocol generator
user send a scientfic message in the first phase 
an example of this could be (do not hard code just for u (ai) to understand)

"""
Supplementing C57BL/6 mice with Lactobacillus rhamnosus GG for 4 weeks will reduce intestinal permeability by at least 30% compared to controls, measured by FITC-dextran assay, due to upregulation of tight junction proteins claudin-1 and occludin
"""

Backend 
3 phases 

first phase the user send a Scientific question
Ai Will analysis the question and all key words and finds the nesseasy info , like Domian and area of work and store it in a senior professioal way in mongodb database (backgorund process)



second phase the search phase  (use llm to do the seach by using search engine)
run a quick check: has this experiment, or something very close to it, been done before?
Think of this as a plagiarism check, but for science. It’s not a deep literature review — it’s a fast signal that tells the scientist whether they’re breaking new ground or building on existing work. The output should be simple:
A novelty signal: “not found”, “similar work exists”, or “exact match found”
1–3 relevant references where applicable, so the scientist can follow up
Use any literature source you like — arXiv, Semantic Scholar, protocol repositories, or others. The source matters less than the signal being accurate and fast.

this should be fast and accurate use both hybrid sematic search and fuzzy search and another llm check if the output and retived data which are really relevant and which are not 

and then store the relevant once agin in mango db (will aslo will need redis as fast retrive )




phase 3 (save also in dateabase)
if a similar experiment was found use it input to the help agentic model in building the plan 

user hit generate a plan
this should be an Agent (langgraph) that uses nesseasy tools and multi agent  and skills
https://docs.langchain.com/oss/python/langchain/multi-agent/skills
skills like biologis / chemestist / ext...


Protocol — step-by-step methodology grounded in real published protocols
Materials and supply chain — specific reagents, catalog numbers, suppliers
Budget — realistic cost estimate with line items
Timeline — phased breakdown with dependencies
Validation approach — how success or failure will be measured (LLM for validation)


The user will be able to update / change / add / remove the plan / budget / timeline and  save it in database
also add it a feedback loop that will feed the agetic model in there future desion 
keep what has change what it was and why it was changed

Literature Quality Control Step
Before generating the plan, run a quick check: has this experiment, or something very close to it, been done before?
Think of this as a plagiarism check, but for science. It’s not a deep literature review — it’s a fast signal that tells the scientist whether they’re breaking new ground or building on existing work. The output should be simple:
A novelty signal: “not found”, “similar work exists”, or “exact match found”
1–3 relevant references where applicable, so the scientist can follow up
Use any literature source you like — arXiv, Semantic Scholar, protocol repositories, or others. The source matters less than the signal being accurate and fast.


Primary Challenge: Full Experiment Planning
This is where you can make your mark. Can you build the tool that a real PI would actually want to use? Can you generate an experiment plan so complete, so operationally grounded, that a lab could pick it up on Monday and start running it by Friday? Here's what that looks like in practice — a plan that includes:
Protocol — step-by-step methodology grounded in real published protocols
Materials and supply chain — specific reagents, catalog numbers, suppliers
Budget — realistic cost estimate with line items
Timeline — phased breakdown with dependencies
Validation approach — how success or failure will be measured





Stretch Goal: Scientist Review — Closing the Learning Loop
This is the hardest challenge in the brief, and the one with the highest ceiling.
The core idea: every time a scientist reviews and corrects a generated plan, that feedback becomes a training signal. Over time, the system gets better at generating plans for similar experiment types — learning from expert knowledge rather than just retrieving it.
What this looks like in practice:
A structured review interface where a scientist can rate, correct, and annotate sections of the plan — protocol steps, reagent choices, budget lines, timeline assumptions
A feedback store that captures corrections in structured form, tagged by experiment type and domain
A generation layer that incorporates prior feedback when producing new plans of a similar type — at minimum as few-shot examples, at best as a lightweight fine-tuning loop
The demo that wins this stretch goal is one where a judge can watch the system generate a plan, a scientist leave structured corrections, and the next plan for a similar experiment visibly reflect those corrections — without being explicitly re-prompted.



The potential domains (but not only) ----> helps inn the
Healthcare
climent science
biotechnology
biology
chemisty
enginnering anf industery


The UI
Build a polished end-to-end interface. Submitted projects will be evaluated on both the quality of the generated plan and the quality of the experience.
The UI should make it easy to:
Enter a scientific question in plain language
See the literature QC result clearly before the plan is generated
Read and navigate the full experiment plan
Understand the budget, timeline, and materials at a glance



Hints and Resources
Protocol Repositories
protocols.io: largest active repository, structured format: protocols.io
Bio-protocol: peer-reviewed, linked to papers: bio-protocol.org
Nature Protocols: premium detail: nature.com/nprot
JOVE: video protocols with written transcripts: jove.com
OpenWetWare: community protocols: openwetware.org
Supplier References
Thermo Fisher application notes: thermofisher.com/us/en/home/technical-resources/application-notes.html
Sigma-Aldrich technical bulletins: sigmaaldrich.com/US/en/technical-documents
Promega protocols: promega.com/resources/protocols
Qiagen protocols: qiagen.com/us/resources/resourcedetail?id=protocols
IDT primer design and qPCR: idtdna.com/pages/tools

Reagent and Cell Line References
ATCC cell line protocols: atcc.org
Addgene cloning and transfection: addgene.org/protocols
Scientific Standards
MIQE Guidelines for qPCR: ncbi.nlm.nih.gov/pmc/articles/PMC2737408
