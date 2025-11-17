"""
Backend API Tests - Procurement Endpoints
Tests for vendor request management and dashboard
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime

from app.main import app

client = TestClient(app)


@pytest.mark.asyncio
class TestVendorRequest:
    """Test vendor request creation"""
    
    async def test_create_vendor_request_success(self):
        """Test successful vendor request creation"""
        response = client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "Test Vendor Inc",
                "vendor_email": f"test-{datetime.now().timestamp()}@example.com",
                "requested_by": "procurement@example.com",
                "business_type": "LLC",
                "industry_sector": "Technology"
            }
        )
        assert response.status_code == 201
        data = response.json()
        assert "vendor_id" in data
        assert "onboarding_token" in data
    
    async def test_create_vendor_request_validation(self):
        """Test vendor request validation"""
        response = client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "",  # Empty required field
                "vendor_email": "invalid-email"  # Invalid email
            }
        )
        assert response.status_code == 422
    
    async def test_create_vendor_request_duplicate_email(self):
        """Test duplicate vendor email handling"""
        email = f"duplicate-{datetime.now().timestamp()}@example.com"
        
        # Create first request
        client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "Vendor 1",
                "vendor_email": email,
                "requested_by": "procurement@example.com",
                "business_type": "LLC",
                "industry_sector": "Technology"
            }
        )
        
        # Try to create duplicate
        response = client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "Vendor 2",
                "vendor_email": email,
                "requested_by": "procurement@example.com",
                "business_type": "LLC",
                "industry_sector": "Technology"
            }
        )
        # Should either reject or handle gracefully
        assert response.status_code in [400, 201]


@pytest.mark.asyncio
class TestVendorList:
    """Test vendor list retrieval"""
    
    async def test_get_vendors_success(self):
        """Test successful vendor list retrieval"""
        response = client.get("/api/procurement/vendors")
        assert response.status_code == 200
        data = response.json()
        assert "vendors" in data
        assert "total" in data
    
    async def test_get_vendors_with_filters(self):
        """Test vendor list with filters"""
        response = client.get(
            "/api/procurement/vendors",
            params={
                "status": "pending",
                "page": 1,
                "page_size": 10
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data["vendors"], list)
    
    async def test_get_vendors_search(self):
        """Test vendor search"""
        response = client.get(
            "/api/procurement/vendors",
            params={"search": "Test Vendor"}
        )
        assert response.status_code == 200
    
    async def test_get_vendors_pagination(self):
        """Test vendor list pagination"""
        # First page
        response1 = client.get(
            "/api/procurement/vendors",
            params={"page": 1, "page_size": 5}
        )
        assert response1.status_code == 200
        
        # Second page
        response2 = client.get(
            "/api/procurement/vendors",
            params={"page": 2, "page_size": 5}
        )
        assert response2.status_code == 200
        
        # Verify different results
        data1 = response1.json()
        data2 = response2.json()
        if len(data1["vendors"]) > 0 and len(data2["vendors"]) > 0:
            assert data1["vendors"][0]["id"] != data2["vendors"][0]["id"]


@pytest.mark.asyncio
class TestVendorDetails:
    """Test vendor details retrieval"""
    
    async def test_get_vendor_details_success(self):
        """Test successful vendor details retrieval"""
        # First create a vendor
        create_response = client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "Details Test Vendor",
                "vendor_email": f"details-{datetime.now().timestamp()}@example.com",
                "requested_by": "procurement@example.com",
                "business_type": "LLC",
                "industry_sector": "Technology"
            }
        )
        vendor_id = create_response.json()["vendor_id"]
        
        # Get vendor details
        response = client.get(f"/api/procurement/vendors/{vendor_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == vendor_id
    
    async def test_get_vendor_details_not_found(self):
        """Test vendor details for non-existent vendor"""
        response = client.get("/api/procurement/vendors/non-existent-id")
        assert response.status_code == 404


@pytest.mark.asyncio
class TestVendorStatusManagement:
    """Test vendor status updates"""
    
    async def test_approve_vendor_success(self):
        """Test successful vendor approval"""
        # Create vendor first
        create_response = client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "Approve Test Vendor",
                "vendor_email": f"approve-{datetime.now().timestamp()}@example.com",
                "requested_by": "procurement@example.com",
                "business_type": "LLC",
                "industry_sector": "Technology"
            }
        )
        vendor_id = create_response.json()["vendor_id"]
        
        # Approve vendor
        response = client.post(f"/api/procurement/vendors/{vendor_id}/approve")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "approved"
    
    async def test_reject_vendor_success(self):
        """Test successful vendor rejection"""
        # Create vendor first
        create_response = client.post(
            "/api/procurement/vendor-request",
            json={
                "vendor_name": "Reject Test Vendor",
                "vendor_email": f"reject-{datetime.now().timestamp()}@example.com",
                "requested_by": "procurement@example.com",
                "business_type": "LLC",
                "industry_sector": "Technology"
            }
        )
        vendor_id = create_response.json()["vendor_id"]
        
        # Reject vendor
        response = client.post(
            f"/api/procurement/vendors/{vendor_id}/reject",
            json={"reason": "Incomplete documentation"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "rejected"


@pytest.mark.asyncio
class TestDashboardMetrics:
    """Test dashboard metrics endpoint"""
    
    async def test_get_metrics_success(self):
        """Test successful metrics retrieval"""
        response = client.get("/api/procurement/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "total_vendors" in data
        assert "pending_vendors" in data
        assert "approved_vendors" in data
        assert "rejected_vendors" in data


@pytest.mark.asyncio
class TestPDFExport:
    """Test PDF export functionality"""
    
    async def test_export_vendors_pdf_success(self):
        """Test successful PDF export"""
        response = client.get(
            "/api/procurement/vendors/export",
            params={"format": "pdf"}
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
        assert "Content-Disposition" in response.headers
    
    async def test_export_vendors_pdf_with_filters(self):
        """Test PDF export with filters"""
        response = client.get(
            "/api/procurement/vendors/export",
            params={
                "format": "pdf",
                "status": "approved"
            }
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"

