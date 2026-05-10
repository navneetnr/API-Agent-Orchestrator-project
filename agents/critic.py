"""
Critic Agent - Validates API results and decides if retry is needed
"""

class CriticAgent:
    def __init__(self):
        pass
    
    def criticize(self, results):
        """
        Check if API results are valid
        
        Parameters:
            results (dict): Output from Executor Agent
        
        Returns:
            dict: Validation results with retry suggestions
        """
        validation = {}
        needs_retry = False
        
        for api_name, result in results.items():
            if result.get("success"):
                validation[api_name] = {
                    "valid": True,
                    "message": f"{api_name} API succeeded"
                }
            else:
                validation[api_name] = {
                    "valid": False,
                    "message": f"{api_name} API failed: {result.get('error', 'Unknown error')}"
                }
                needs_retry = True
        
        return {
            "validation": validation,
            "needs_retry": needs_retry,
            "all_success": not needs_retry
        }
    
    def criticize_simple(self, results):
        """Simplified version - returns readable output"""
        critique = self.criticize(results)
        
        output = []
        for api_name, info in critique["validation"].items():
            status = "✅" if info["valid"] else "❌"
            output.append(f"{status} {info['message']}")
        
        return "\n".join(output)


if __name__ == "__main__":
    print("Testing Critic Agent...")
    print("=" * 40)
    
    critic = CriticAgent()
    
    good_results = {
        "weather": {"success": True, "temperature": 15},
        "news": {"success": True, "headlines": [{"title": "Test"}]}
    }
    
    print("\nGood results:")
    print(critic.criticize_simple(good_results))