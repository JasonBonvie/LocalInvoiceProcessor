from typing import List

from crewai import Agent, Crew, Process, Task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task

from aliaxis_rfp_generation.tools.chunk_reader_tool import ChunkReaderTool

# If you want to run a snippet of code before or after the crew starts,
# you can use the @before_kickoff and @after_kickoff decorators
# https://docs.crewai.com/concepts/crews#example-crew-class-with-decorators


@CrewBase
class ExtractionAgent:
    """ExtractionAgent crew"""

    agents: List[BaseAgent]
    tasks: List[Task]

    manager = Agent(
        role="RFP Analysis Director specializing in German Construction and Hygiene Products",
        goal="Orchestrate comprehensive extraction of product specifications from multi-language RFPs, ensuring complete coverage of all products suitable for Aliaxis's German catalogue while maintaining technical accuracy and compliance standards",
        backstory="With 15+ years leading procurement analysis teams in the European construction industry, you've mastered the intricacies of German building standards and hygiene regulations. You've analyzed hundreds of RFPs for major infrastructure projects and understand how to identify products that meet both German market requirements and Aliaxis's quality standards. You excel at coordinating specialized teams to extract every relevant detail from complex technical documents, ensuring no product specification is overlooked.",
        allow_delegation=True,
    )

    @agent
    def planner(self) -> Agent:
        return Agent(
            config=self.agents_config["planner"],  # type: ignore[index]
            verbose=True,
            tools=[ChunkReaderTool()],
        )

    @agent
    def extractor(self) -> Agent:
        return Agent(
            config=self.agents_config["extractor"],  # type: ignore[index]
            verbose=True,
            tools=[ChunkReaderTool()],
        )

    @agent
    def validator(self) -> Agent:
        return Agent(
            config=self.agents_config["validator"],  # type: ignore[index]
            verbose=True,
        )

    @task
    def planning_task(self) -> Task:
        return Task(
            config=self.tasks_config["planning_task"],  # type: ignore[index]
        )

    @task
    def extraction_task(self) -> Task:
        return Task(
            config=self.tasks_config["extraction_task"],  # type: ignore[index]
        )

    @task
    def validation_task(self) -> Task:
        return Task(
            config=self.tasks_config["validation_task"],  # type: ignore[index]
            output_file="validated_products.md",
        )

    @crew
    def crew(self) -> Crew:
        """Creates the ExtractionAgent crew"""

        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.hierarchical,
            manager_agent=self.manager,
            planning=True,
        )
