#!/usr/bin/env python
"""
Script to run all food delivery platform spiders
"""
import argparse
import subprocess
import sys


def run_spider(spider_name, city=None, zip_code=None):
    """Run a single spider"""
    cmd = ['scrapy', 'crawl', spider_name]
    
    if city:
        cmd.extend(['-a', f'city={city}'])
    elif zip_code:
        cmd.extend(['-a', f'zip_code={zip_code}'])
    else:
        print(f"Error: Must provide either city or zip_code for {spider_name}")
        return False
    
    print(f"\n{'='*60}")
    print(f"Running {spider_name} spider...")
    print(f"{'='*60}\n")
    
    try:
        result = subprocess.run(cmd, check=True)
        print(f"\n✓ {spider_name} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"\n✗ {spider_name} failed with error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Run all food delivery platform spiders'
    )
    parser.add_argument(
        '--city',
        type=str,
        help='City name to search (e.g., "New York")'
    )
    parser.add_argument(
        '--zip_code',
        type=str,
        help='ZIP code to search (e.g., "10001")'
    )
    
    args = parser.parse_args()
    
    if not args.city and not args.zip_code:
        parser.error("Must provide either --city or --zip_code")
    
    spiders = ['doordash', 'ubereats', 'grubhub']
    results = {}
    
    print("\n" + "="*60)
    print("Food Delivery Menu Crawler - Running All Spiders")
    print("="*60)
    
    for spider in spiders:
        results[spider] = run_spider(
            spider,
            city=args.city,
            zip_code=args.zip_code
        )
    
    # Summary
    print("\n" + "="*60)
    print("Summary")
    print("="*60)
    for spider, success in results.items():
        status = "✓ Success" if success else "✗ Failed"
        print(f"{spider:15} {status}")
    
    if all(results.values()):
        print("\nAll spiders completed successfully!")
        return 0
    else:
        print("\nSome spiders failed. Check logs for details.")
        return 1


if __name__ == '__main__':
    sys.exit(main())

