import redis
import json
import hashlib
from typing import Optional, Dict, Any
from datetime import datetime

from src.config.settings import get_settings

settings = get_settings()


class RedisCache:
    """
    Generic Redis cache manager for query-response pairs.
    Supports any type of query, not limited to countries/capitals.
    """
    
    def __init__(self):
        """Initialize Redis connection with configuration from settings"""
        self.client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            password=settings.REDIS_PASSWORD,
            db=settings.REDIS_DB,
            ssl=settings.REDIS_SSL,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5,
            retry_on_timeout=True,
            health_check_interval=30
        )
        self.default_ttl = settings.CACHE_TTL
        self._test_connection()
    
    def _test_connection(self):
        """Test Redis connection on initialization"""
        try:
            self.client.ping()
        except redis.ConnectionError as e:
            raise
    
    def _generate_key(self, query: str) -> str:
        """
        Generate consistent hash key for any query.
        Uses SHA256 to create unique, deterministic keys.
        """
        query_normalized = query.strip().lower()
        hash_object = hashlib.sha256(query_normalized.encode())
        return f"query:{hash_object.hexdigest()}"
    
    def get(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached response for a query.
        Calculates confidence based on cache age (fresher = higher confidence).
        
        Args:
            query: User's question/query string
            
        Returns:
            Dict with response data if found, None otherwise
        """
        try:
            key = self._generate_key(query)
            cached_data = self.client.get(key)
            
            if cached_data:
                self.client.incr("stats:cache_hits")
                data = json.loads(cached_data)
                
                # Calculate confidence based on cache age
                cached_time = datetime.fromisoformat(data["timestamp"])
                current_time = datetime.utcnow()
                age_seconds = (current_time - cached_time).total_seconds()
                ttl = data.get("ttl", self.default_ttl)
                
                # Confidence decreases as cache ages
                # Fresh cache (0s old) = 1.0 confidence
                # About to expire (ttl seconds old) = ~0.0 confidence
                confidence = max(0.0, min(1.0, 1.0 - (age_seconds / ttl)))
                data["confidence"] = round(confidence, 2)
                data["age_seconds"] = round(age_seconds, 0)
                
                return data
            else:
                self.client.incr("stats:cache_misses")
                return None
                
        except redis.RedisError as e:
            print(f"Redis GET error: {e}")
            return None
    
    def set(
        self, 
        query: str, 
        response: str, 
        source: str = "llm",
        ttl: Optional[int] = None
    ) -> bool:
        """
        Cache a query-response pair with metadata.
        Confidence is calculated dynamically based on cache age when retrieved.
        
        Args:
            query: User's question/query string
            response: Answer/response to cache
            source: Where response came from ('llm', 'cache', 'api')
            ttl: Time-to-live in seconds (None = use default)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            key = self._generate_key(query)
            
            cache_entry = {
                "query": query,
                "response": response,
                "source": source,
                "timestamp": datetime.utcnow().isoformat(),
                "ttl": ttl or self.default_ttl
            }
            
            self.client.setex(
                key,
                ttl or self.default_ttl,
                json.dumps(cache_entry)
            )
            
            return True
            
        except redis.RedisError as e:
            print(f"Redis SET error: {e}")
            return False
    
    def delete(self, query: str) -> bool:
        """
        Delete a cached query.
        
        Args:
            query: Query to remove from cache
            
        Returns:
            True if deleted, False otherwise
        """
        try:
            key = self._generate_key(query)
            return bool(self.client.delete(key))
        except redis.RedisError as e:
            print(f"Redis DELETE error: {e}")
            return False
    
    def clear_all(self) -> bool:
        """
        Clear all cached queries (keeps stats).
        Use with caution!
        """
        try:
            for key in self.client.scan_iter("query:*"):
                self.client.delete(key)
            return True
        except redis.RedisError as e:
            print(f"Redis CLEAR error: {e}")
            return False
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dict with cache performance metrics
        """
        try:
            hits = int(self.client.get("stats:cache_hits") or 0)
            misses = int(self.client.get("stats:cache_misses") or 0)
            llm_calls = int(self.client.get("stats:llm_calls") or 0)
            
            total_requests = hits + misses
            hit_rate = (hits / total_requests * 100) if total_requests > 0 else 0
            
            cost_per_call = 0.001
            total_cost_without_cache = total_requests * cost_per_call
            actual_cost = llm_calls * cost_per_call
            savings = total_cost_without_cache - actual_cost
            
            return {
                "cache_hits": hits,
                "cache_misses": misses,
                "llm_calls": llm_calls,
                "total_requests": total_requests,
                "hit_rate_percentage": round(hit_rate, 2),
                "estimated_savings_usd": round(savings, 4),
                "total_cost_usd": round(actual_cost, 4),
                "cost_without_cache_usd": round(total_cost_without_cache, 4)
            }
        except redis.RedisError as e:
            print(f"Redis STATS error: {e}")
            return {}
    
    def increment_llm_calls(self):
        """Increment LLM call counter"""
        try:
            self.client.incr("stats:llm_calls")
        except redis.RedisError as e:
            print(f"Redis INCREMENT error: {e}")
    
    def health_check(self) -> Dict[str, Any]:
        """
        Check Redis health and connection status.
        
        Returns:
            Dict with health status
        """
        try:
            info = self.client.info()
            return {
                "status": "healthy",
                "connected": True,
                "redis_version": info.get("redis_version"),
                "used_memory_human": info.get("used_memory_human"),
                "connected_clients": info.get("connected_clients"),
                "uptime_in_days": info.get("uptime_in_days")
            }
        except redis.RedisError as e:
            return {
                "status": "unhealthy",
                "connected": False,
                "error": str(e)
            }
