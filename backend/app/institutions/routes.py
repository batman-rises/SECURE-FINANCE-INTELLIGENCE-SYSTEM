
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status

from app.database import db
from app.auth.dependencies import require_roles
from app.institutions.schemas import InstitutionCreate

from bson import ObjectId
from bson.errors import InvalidId
from app.institutions.schemas import InstitutionMemberAssign

# Create a separate router for institution-related APIs.
router = APIRouter(
    prefix="/institutions",
    tags=["Institutions"]
)


# Register a new financial institution.
# Only authorized consortium administrators can perform this operation.
@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_institution(
    institution: InstitutionCreate,
    current_user: dict = Depends(require_roles("consortium_admin"))
):

    # Normalize the institution code to avoid case-sensitive duplicates.
    institution_code = institution.institution_code.upper()

    # Check whether an institution with the same code already exists.
    existing_institution = db.institutions.find_one({
        "institution_code": institution_code
    })

    if existing_institution:
        raise HTTPException(
            status_code=400,
            detail="Institution already registered"
        )

    # Prepare the institution document before saving it in MongoDB.
    new_institution = {
        "institution_name": institution.institution_name,
        "institution_code": institution_code,
        "institution_type": institution.institution_type,
        "status": "active",
        "created_by": current_user["user_id"],
        "created_at": datetime.now(timezone.utc)
    }

    # Insert the new institution and obtain its MongoDB-generated ID.
    result = db.institutions.insert_one(new_institution)

    # Return the registration confirmation and institution details.
    return {
        "message": "Institution registered successfully",
        "institution_id": str(result.inserted_id),
        "institution_name": institution.institution_name,
        "institution_code": institution_code,
        "institution_type": institution.institution_type,
        "status": "active"
    }


# Assign an existing user to a financial institution.
# Only consortium administrators can manage institution memberships.
"""
Understand the execution flow
1. Validate both MongoDB IDs.
2. Check whether the institution exists and is active.
3. Check whether the user exists.
4. Prevent assigning a user who already belongs to an institution.
5. Update the user's institution_id in MongoDB.
"""
@router.post("/{institution_id}/members")
def assign_institution_member(
    institution_id: str,
    member: InstitutionMemberAssign,
    current_user: dict = Depends(require_roles("consortium_admin"))
):

    # Convert the supplied IDs into MongoDB ObjectIds.
    try:
        institution_object_id = ObjectId(institution_id)
        user_object_id = ObjectId(member.user_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid institution ID or user ID"
        )

    # Verify that the requested institution exists and is active.
    institution = db.institutions.find_one({
        "_id": institution_object_id,
        "status": "active"
    })

    if not institution:
        raise HTTPException(
            status_code=404,
            detail="Active institution not found"
        )

    # Verify that the user exists before assigning membership.
    user = db.users.find_one({"_id": user_object_id})

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Prevent assigning an account that already belongs to another institution.
    existing_institution_id = user.get("institution_id")

    if existing_institution_id:
        raise HTTPException(
            status_code=409,
            detail="User already belongs to an institution"
        )

    # Update the user's institution association in MongoDB.
    result = db.users.update_one(
        {
            "_id": user_object_id,
            "$or": [
                {"institution_id": {"$exists": False}},
                {"institution_id": None}
            ]
        },
        {
            "$set": {
                "institution_id": str(institution_object_id)
            }
        }
    )

    if result.modified_count == 0:
        raise HTTPException(
            status_code=409,
            detail="Membership could not be assigned"
        )

    return {
        "message": "User assigned to institution successfully",
        "user_id": member.user_id,
        "institution_id": str(institution_object_id),
        "institution_name": institution["institution_name"]
    }



# Retrieve all members belonging to a specific institution.
# Only consortium administrators can view the membership list.
"""
What are we learning here?
- find() retrieves multiple matching MongoDB documents.
- We use a projection to retrieve only selected fields.
- Password hashes and other unnecessary user data are not exposed.
- The endpoint is protected by require_roles("consortium_admin").
"""
@router.get("/{institution_id}/members")
def get_institution_members(
    institution_id: str,
    current_user: dict = Depends(require_roles("consortium_admin"))
):

    # Validate and convert the institution ID.
    try:
        institution_object_id = ObjectId(institution_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid institution ID"
        )

    # Verify that the institution exists.
    institution = db.institutions.find_one({
        "_id": institution_object_id
    })

    if not institution:
        raise HTTPException(
            status_code=404,
            detail="Institution not found"
        )

    # Retrieve users associated with this institution.
    members = list(db.users.find(
        {"institution_id": institution_id},
        {
            "_id": 1,
            "name": 1,
            "email": 1,
            "role": 1
        }
    ))

    # Format the member details without exposing sensitive information.
    member_list = [
        {
            "user_id": str(member["_id"]),
            "name": member.get("name"),
            "email": member.get("email"),
            "role": member.get("role")
        }
        for member in members
    ]

    return {
        "institution_id": institution_id,
        "institution_name": institution["institution_name"],
        "total_members": len(member_list),
        "members": member_list
    }



# Remove a user's association with a financial institution.
# Only consortium administrators can perform this operation.
"""
What does this accomplish?
- Removes the user's institution_id.
- Keeps the user account intact.
- Prevents accidentally removing a user from the wrong institution.
- Restricts this operation to consortium administrators.
"""
@router.delete("/{institution_id}/members/{user_id}")
def remove_institution_member(
    institution_id: str,
    user_id: str,
    current_user: dict = Depends(require_roles("consortium_admin"))
):

    # Validate both MongoDB IDs.
    try:
        institution_object_id = ObjectId(institution_id)
        user_object_id = ObjectId(user_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid institution ID or user ID"
        )

    # Verify that the institution exists.
    institution = db.institutions.find_one({
        "_id": institution_object_id
    })

    if not institution:
        raise HTTPException(
            status_code=404,
            detail="Institution not found"
        )

    # Remove the institution association only if it matches.
    result = db.users.update_one(
        {
            "_id": user_object_id,
            "institution_id": institution_id
        },
        {
            "$unset": {"institution_id": ""}
        }
    )

    if result.modified_count == 0:
        raise HTTPException(
            status_code=404,
            detail="User is not a member of this institution"
        )

    return {
        "message": "Institution membership removed successfully",
        "user_id": user_id,
        "institution_id": institution_id
    }
