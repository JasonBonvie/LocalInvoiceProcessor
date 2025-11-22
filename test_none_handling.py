"""
Test file to reproduce and fix the NoneType extraction results issue
Run with: uv run python test_none_handling.py
"""

import asyncio
import json
from pydantic import BaseModel, Field
from typing import Optional


# Simulated Pydantic model matching RFPExtractionResult
class ProductMatch(BaseModel):
    item_number: str = Field(description="Item number from RFP")
    description: str = Field(description="Product description")
    confidence: float = Field(ge=0, le=1)
    matched_product_id: Optional[str] = None


class RFPExtractionResult(BaseModel):
    chunk_id: int
    products: list[ProductMatch]
    total_matches: int


# Simulate the problematic flow
class SimulatedState(BaseModel):
    full_extraction_results: list[RFPExtractionResult] = Field(default=[])


async def simulate_agent_task(task_id: int, should_fail: bool, semaphore):
    """Simulates an agent extraction task that may fail"""
    async with semaphore:
        try:
            if should_fail:
                raise Exception(f"Simulated failure for task {task_id}")

            # Simulate processing time
            await asyncio.sleep(0.1)

            return RFPExtractionResult(
                chunk_id=task_id,
                products=[
                    ProductMatch(
                        item_number=f"ITEM-{task_id}",
                        description=f"Product from chunk {task_id}",
                        confidence=0.9,
                        matched_product_id=f"PROD-{task_id}",
                    )
                ],
                total_matches=1,
            )
        except Exception as e:
            print(f"⚠ Task {task_id} failed: {e}")
            return None  # This is what happens in the current code


async def test_broken_approach():
    """Reproduce the original bug"""
    print("\n" + "=" * 80)
    print("TEST 1: BROKEN APPROACH (Current Code)")
    print("=" * 80)

    state = SimulatedState()
    semaphore = asyncio.Semaphore(3)

    # Simulate 5 tasks, with tasks 1 and 3 failing
    tasks = [
        simulate_agent_task(0, False, semaphore),
        simulate_agent_task(1, True, semaphore),   # This will fail
        simulate_agent_task(2, False, semaphore),
        simulate_agent_task(3, True, semaphore),   # This will fail
        simulate_agent_task(4, False, semaphore),
    ]

    results = await asyncio.gather(*tasks)

    # Current broken code - appends all results including None
    for result in results:
        state.full_extraction_results.append(result)

    print(f"Total results collected: {len(state.full_extraction_results)}")
    print(f"None values in results: {sum(1 for r in state.full_extraction_results if r is None)}")

    # Try to save to JSON - this will fail!
    try:
        json_data = [
            result.model_dump() for result in state.full_extraction_results
        ]
        print(f"✓ Successfully created JSON data: {len(json_data)} items")
        return True
    except AttributeError as e:
        print(f"✗ FAILED: {e}")
        return False


async def test_fixed_approach():
    """Fixed approach - filter None and track statistics"""
    print("\n" + "=" * 80)
    print("TEST 2: FIXED APPROACH (Recommended)")
    print("=" * 80)

    state = SimulatedState()
    semaphore = asyncio.Semaphore(3)

    tasks = [
        simulate_agent_task(0, False, semaphore),
        simulate_agent_task(1, True, semaphore),
        simulate_agent_task(2, False, semaphore),
        simulate_agent_task(3, True, semaphore),
        simulate_agent_task(4, False, semaphore),
    ]

    results = await asyncio.gather(*tasks)

    # Track statistics
    successful_count = 0
    failed_count = 0
    failed_chunks = []

    # FIX: Filter None values before appending
    for idx, result in enumerate(results):
        if result is not None:
            state.full_extraction_results.append(result)
            successful_count += 1
        else:
            failed_count += 1
            failed_chunks.append(idx)

    print(f"\nExtraction Summary:")
    print(f"  ✓ Successful chunks: {successful_count}")
    print(f"  ✗ Failed chunks: {failed_count} {failed_chunks if failed_chunks else ''}")
    print(f"  📊 Success rate: {successful_count / len(results) * 100:.1f}%")

    # Try to save to JSON
    try:
        json_data = [
            result.model_dump() for result in state.full_extraction_results
        ]

        json_output = json.dumps(json_data, indent=2, ensure_ascii=False, default=str)

        print(f"\n✓ Successfully created JSON data: {len(json_data)} items")
        print(f"✓ JSON size: {len(json_output)} bytes")

        # Optionally save to file
        with open("tmp/test_extraction_results.json", "w", encoding="utf-8") as f:
            f.write(json_output)
        print(f"✓ Saved to tmp/test_extraction_results.json")

        return True
    except Exception as e:
        print(f"\n✗ FAILED to save: {e}")
        return False


async def main():
    """Run all tests"""
    print("Testing extraction results handling with None values\n")

    # Test 1: Reproduce the bug
    result1 = await test_broken_approach()

    # Test 2: Fixed approach
    result2 = await test_fixed_approach()

    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"Broken approach (current code): {'FAILED ✗ (as expected)' if not result1 else 'PASSED ✓'}")
    print(f"Fixed approach: {'PASSED ✓' if result2 else 'FAILED ✗'}")

    if result2:
        print("\n✅ Fix verified! Apply this to main.py:")
        print("""
        # In analyze_chunks method, replace:
        for result in results:
            self.state.full_extraction_results.append(result)

        # With:
        successful_count = 0
        failed_count = 0
        for idx, result in enumerate(results):
            if result is not None:
                self.state.full_extraction_results.append(result)
                successful_count += 1
            else:
                failed_count += 1

        print(f"Extraction: {successful_count} succeeded, {failed_count} failed")
        """)


if __name__ == "__main__":
    import os
    os.makedirs("tmp", exist_ok=True)
    asyncio.run(main())
