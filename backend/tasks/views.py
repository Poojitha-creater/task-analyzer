from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import TaskSerializer
from .scoring import score_task, calculate_priority_label

class AnalyzeTasks(APIView):
    def post(self, request):
        strategy = request.query_params.get("strategy", "smart")
        serializer = TaskSerializer(data=request.data.get("tasks"), many=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        tasks = serializer.validated_data

        try:
            scores = []
            for t in tasks:
                score, explanation = score_task(t, tasks, strategy)
                t["score"] = score
                t["explanation"] = explanation
                scores.append(score)

            # Calculate priority labels
            for t in tasks:
                t["priority_label"] = calculate_priority_label(t["score"], scores)

            tasks = sorted(tasks, key=lambda x: x["score"], reverse=True)
            return Response(tasks)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class SuggestTasks(APIView):
    def get(self, request):
        # Sample tasks for demonstration
        sample_tasks = [
            {"id": 1, "title": "Fix critical bug", "due_date": "2023-12-01", "estimated_hours": 2, "importance": 9, "dependencies": []},
            {"id": 2, "title": "Write documentation", "due_date": "2023-12-15", "estimated_hours": 4, "importance": 6, "dependencies": []},
            {"id": 3, "title": "Refactor code", "due_date": "2023-12-10", "estimated_hours": 6, "importance": 7, "dependencies": [1]},
            {"id": 4, "title": "Update dependencies", "due_date": "2023-12-05", "estimated_hours": 1, "importance": 5, "dependencies": []},
            {"id": 5, "title": "Plan next sprint", "due_date": "2023-12-20", "estimated_hours": 3, "importance": 8, "dependencies": []},
        ]

        try:
            scores = []
            for t in sample_tasks:
                score, explanation = score_task(t, sample_tasks, "smart")
                t["score"] = score
                t["explanation"] = explanation
                scores.append(score)

            # Calculate priority labels
            for t in sample_tasks:
                t["priority_label"] = calculate_priority_label(t["score"], scores)

            # Sort and take top 3
            sorted_tasks = sorted(sample_tasks, key=lambda x: x["score"], reverse=True)[:3]
            return Response(sorted_tasks)
        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
