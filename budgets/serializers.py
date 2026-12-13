from rest_framework import serializers
class EstimateSerializer(serializers.Serializer):
    destination = serializers.SlugField()
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    travelers = serializers.IntegerField(min_value=1, max_value=20, default=1)
    style = serializers.ChoiceField(choices=["budget", "standard", "luxury"], default="standard")
    origin = serializers.CharField(max_length=120, required=False, default="Your city")
    def validate(self, data):
        if data["end_date"] <= data["start_date"]: raise serializers.ValidationError("Return date must be after departure date.")
        return data
