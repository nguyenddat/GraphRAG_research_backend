from uuid import UUID
from typing import List, Tuple

import matplotlib.pyplot as plt
import networkx as nx
from collections import defaultdict, deque

from models.hierarchical_doc import SectionNode, HeaderTypeEnum
from models.graph import (
    FeatureEntity,
    IntendedUser,
    StepEntity,
    InstructionEntity,
    StepEdge,
    GraphBuildResult,
)
from services.llm_service import llm_service


class GraphService:

    def tree_to_graph(self, tree: List[SectionNode]) -> GraphBuildResult:

        feature = None
        intended_user = None
        instruction = None
        steps: List[StepEntity] = []
        step_edges: List[StepEdge] = []

        for root in tree:
            if root.header_type == HeaderTypeEnum.feature:
                feature = FeatureEntity(
                    content=root.content,
                    embedding=llm_service.embed(root.content)
                )

                for child in root.children:

                    if child.header_type == HeaderTypeEnum.intended_user:
                        intended_user = self._process_intended_user(child)

                    elif child.header_type == HeaderTypeEnum.instruction:
                        instruction, steps, step_edges = self._process_instruction(child)

        return GraphBuildResult(
            feature=feature,
            intended_user=intended_user,
            instruction=instruction,
            steps=steps,
            step_edges=step_edges,
        )

    # INSTRUCTION PROCESSING (recursive DAG builder)
    def _process_instruction(self, node: SectionNode):

        instruction = InstructionEntity(content=node.content)
        steps: List[StepEntity] = []
        step_edges: List[StepEdge] = []

        sorted_children = sorted(node.children, key=lambda x: x.order_id)

        prev_last_ids: List[UUID] = []

        for child in sorted_children:
            if child.header_type == HeaderTypeEnum.step:

                first_id, last_ids = self._build_step_recursive(
                    child,
                    steps,
                    step_edges,
                )

                # nối từ step trước đó sang step hiện tại
                for prev_id in prev_last_ids:
                    step_edges.append(
                        StepEdge(from_step=prev_id, to_step=first_id)
                    )

                prev_last_ids = last_ids

        return instruction, steps, step_edges

    # RECURSIVE STEP BUILDER
    def _build_step_recursive(
        self,
        node: SectionNode,
        steps: List[StepEntity],
        step_edges: List[StepEdge],
    ) -> Tuple[UUID, List[UUID]]:

        # tạo step hiện tại
        step = self._build_step(node)
        steps.append(step)

        current_id = step.id

        sorted_children = sorted(node.children, key=lambda x: x.order_id)

        prev_last_ids: List[UUID] = [current_id]

        for child in sorted_children:
            # CASE 1: step lồng
            if child.header_type == HeaderTypeEnum.step:

                first_id, last_ids = self._build_step_recursive(
                    child,
                    steps,
                    step_edges,
                )

                for prev_id in prev_last_ids:
                    step_edges.append(
                        StepEdge(from_step=prev_id, to_step=first_id)
                    )

                prev_last_ids = last_ids

            # CASE 2: choice (branch)
            elif child.header_type == HeaderTypeEnum.choice:
                branch_children = sorted(child.children, key=lambda x: x.order_id)
                
                branch_prev_last_ids: List[UUID] = []  # reset cho mỗi choice
                
                for branch_node in branch_children:
                    if branch_node.header_type == HeaderTypeEnum.step:
                        first_id, last_ids = self._build_step_recursive(
                            branch_node,
                            steps,
                            step_edges,
                        )

                        if not branch_prev_last_ids:
                            # Bước đầu tiên → nối từ current với condition
                            step_edges.append(
                                StepEdge(
                                    from_step=current_id,
                                    to_step=first_id,
                                    condition=child.content.strip(),
                                )
                            )
                        else:
                            # Bước tiếp theo trong branch → nối tuần tự
                            for prev_id in branch_prev_last_ids:
                                step_edges.append(
                                    StepEdge(from_step=prev_id, to_step=first_id)
                                )

                        branch_prev_last_ids = last_ids

                # Mỗi choice đóng góp last_ids của nó vào prev_last_ids
                prev_last_ids.extend(branch_prev_last_ids)
        return current_id, prev_last_ids

    # BUILD STEP ENTITY
    def _build_step(self, node: SectionNode) -> StepEntity:

        summary = node.content.strip()

        content_parts = []
        sorted_children = sorted(node.children, key=lambda x: x.order_id)

        for child in sorted_children:
            if child.is_text() or child.is_image():
                content_parts.append(child.content.strip())

        full_content = "\n".join(content_parts).strip()

        return StepEntity(
            summary=summary,
            content=full_content,
            embedding=llm_service.embed(summary)
        )

    # INTENDED USER
    def _process_intended_user(self, node: SectionNode) -> IntendedUser:

        text_nodes = [c for c in node.children if c.is_text()]
        content = " ".join(t.content.strip() for t in text_nodes)

        return IntendedUser(content=content)

    # DEBUG
    def debug_print(self, result: GraphBuildResult):

        print("\n===== GRAPH BUILD RESULT =====")

        print("\nFeature:")
        print(f"  - {result.feature.id} | {result.feature.content}")

        print("\nIntended User:")
        print(f"  - {result.intended_user.id} | {result.intended_user.content}")

        print("\nInstruction:")
        print(f"  - {result.instruction.id} | {result.instruction.content}")

        print(f"\nSteps ({len(result.steps)}):")
        for s in result.steps:
            print(f"  - {s.id} | {s.summary[:60]}")

        step_map = {s.id: s for s in result.steps}

        print(f"\nStep Edges ({len(result.step_edges)}):")
        for edge in result.step_edges:
            src = step_map.get(edge.from_step)
            tgt = step_map.get(edge.to_step)

            cond = f" [{edge.condition}]" if edge.condition else ""

            print(f"  {src.summary[:30]} --{cond}--> {tgt.summary[:30]}")

        print("\n================================\n")
graph_service = GraphService()