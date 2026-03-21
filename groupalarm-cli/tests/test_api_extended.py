"""Extended tests for Label, Unit, and User API modules"""

import pytest
import json
from unittest.mock import Mock, patch
import pandas as pd

from groupalarm_cli.api.labels import LabelAPI
from groupalarm_cli.api.units import UnitAPI
from groupalarm_cli.api.users import UserAPI
from groupalarm_cli.api.exceptions import GroupAlarmAPIError, ValidationError


# ---------------------------------------------------------------------------
# LabelAPI
# ---------------------------------------------------------------------------
class TestLabelAPIGetAllLabels:
    """Test LabelAPI.get_all_labels"""

    def test_returns_dataframe_with_assigned_count(self):
        client = Mock()
        client.get.return_value = [
            {"id": 1, "name": "A", "color": "#FF0000", "assignees": [10, 20]},
            {"id": 2, "name": "B", "color": "#00FF00", "assignees": []},
        ]
        api = LabelAPI(client)
        df = api.get_all_labels(org_id=1)
        assert len(df) == 2
        assert df.iloc[0]["assigned_users_count"] == 2
        assert df.iloc[1]["assigned_users_count"] == 0

    def test_api_error_propagates(self):
        client = Mock()
        client.get.side_effect = GroupAlarmAPIError(500, "Server Error")
        api = LabelAPI(client)
        with pytest.raises(GroupAlarmAPIError):
            api.get_all_labels(org_id=1)


class TestLabelAPIExists:
    """Test LabelAPI.label_exists edge cases"""

    def test_case_insensitive_match(self):
        client = Mock()
        client.get.return_value = [
            {"id": 1, "name": "Admin", "color": "#FF0000", "assignees": []},
        ]
        api = LabelAPI(client)
        assert api.label_exists(1, "admin") is True
        assert api.label_exists(1, "ADMIN") is True

    def test_empty_dataframe_returns_false(self):
        client = Mock()
        client.get.return_value = [{"id": 1, "name": "X", "assignees": []}]
        api = LabelAPI(client)
        assert api.label_exists(1, "anything") is False

    def test_api_error_returns_false(self):
        client = Mock()
        client.get.side_effect = GroupAlarmAPIError(500, "Error")
        api = LabelAPI(client)
        assert api.label_exists(1, "test") is False


class TestLabelAPIGetIdByName:
    """Test LabelAPI.get_label_id_by_name edge cases"""

    def test_returns_none_for_missing(self):
        client = Mock()
        client.get.return_value = [
            {"id": 1, "name": "Admin", "color": "#FF0000", "assignees": []},
        ]
        api = LabelAPI(client)
        assert api.get_label_id_by_name(1, "Unknown") is None

    def test_api_error_returns_none(self):
        client = Mock()
        client.get.side_effect = GroupAlarmAPIError(500, "Error")
        api = LabelAPI(client)
        assert api.get_label_id_by_name(1, "test") is None


class TestLabelAPICreate:
    """Test LabelAPI.create_label logic"""

    def test_empty_color_raises(self):
        client = Mock()
        api = LabelAPI(client)
        with pytest.raises(ValidationError, match="Color is required"):
            api.create_label(org_id=1, name="Label", color="")

    def test_existing_label_returns_none(self):
        client = Mock()
        client.get.return_value = [
            {"id": 1, "name": "Existing", "color": "#FF0000", "assignees": []},
        ]
        api = LabelAPI(client)
        result = api.create_label(org_id=1, name="Existing", color="#00FF00")
        assert result is None

    def test_optional_fields_in_payload(self):
        client = Mock()
        client.get.return_value = [{"id": 1, "name": "Other", "assignees": []}]
        client.post.return_value = {"id": 99, "name": "New"}
        api = LabelAPI(client)
        api.create_label(org_id=1, name="New", color="#AA0000", description="desc", priority=5)
        call_payload = client.post.call_args[1]["json_data"]
        assert call_payload["description"] == "desc"
        assert call_payload["priority"] == 5

    def test_payload_without_optional_fields(self):
        client = Mock()
        client.get.return_value = [{"id": 1, "name": "Other", "assignees": []}]
        client.post.return_value = {"id": 99, "name": "New"}
        api = LabelAPI(client)
        api.create_label(org_id=1, name="New", color="#AA0000")
        call_payload = client.post.call_args[1]["json_data"]
        assert "description" not in call_payload
        assert "priority" not in call_payload


class TestLabelAPICreateFromDf:
    """Test LabelAPI.create_labels_from_df"""

    def test_empty_df_returns_empty(self):
        client = Mock()
        api = LabelAPI(client)
        result = api.create_labels_from_df(1, pd.DataFrame())
        assert result == []

    def test_missing_columns_raises(self):
        client = Mock()
        api = LabelAPI(client)
        df = pd.DataFrame({"foo": ["bar"]})
        with pytest.raises(ValidationError, match="name.*color"):
            api.create_labels_from_df(1, df)

    def test_creates_labels_from_dataframe(self):
        client = Mock()
        # get_all_labels returns no matching labels
        client.get.return_value = [{"id": 1, "name": "Other", "assignees": []}]
        client.post.return_value = {"id": 10, "name": "L1"}
        api = LabelAPI(client)
        df = pd.DataFrame({
            "name": ["L1", "L2"],
            "color": ["#FF0000", "#00FF00"],
        })
        result = api.create_labels_from_df(1, df)
        assert len(result) == 2

    def test_handles_nan_values(self):
        client = Mock()
        client.get.return_value = [{"id": 1, "name": "Other", "assignees": []}]
        client.post.return_value = {"id": 10, "name": "L1"}
        api = LabelAPI(client)
        df = pd.DataFrame({
            "name": ["L1"],
            "color": ["#FF0000"],
            "description": [float("nan")],
            "priority": [float("nan")],
        })
        result = api.create_labels_from_df(1, df)
        assert len(result) == 1


# ---------------------------------------------------------------------------
# UnitAPI
# ---------------------------------------------------------------------------
class TestUnitAPIGetAllUnits:
    """Test UnitAPI.get_all_units"""

    def test_returns_dataframe(self):
        client = Mock()
        client.get.return_value = [
            {"id": 1, "name": "Unit A", "description": "D"},
        ]
        api = UnitAPI(client)
        df = api.get_all_units(1)
        assert len(df) == 1
        assert df.iloc[0]["name"] == "Unit A"

    def test_api_error_propagates(self):
        client = Mock()
        client.get.side_effect = GroupAlarmAPIError(500, "Error")
        api = UnitAPI(client)
        with pytest.raises(GroupAlarmAPIError):
            api.get_all_units(1)


class TestUnitAPIEnrich:
    """Test UnitAPI.enrich_units_with_label_names"""

    def test_extracts_label_names(self):
        client = Mock()
        api = UnitAPI(client)
        df = pd.DataFrame({
            "id": [1],
            "name": ["Unit A"],
            "unitParts": [[
                {"label": {"name": "Admin"}, "amount": 3},
                {"label": {"name": "User"}, "amount": 5},
            ]],
        })
        result = api.enrich_units_with_label_names(df)
        parts = result.iloc[0]["unitParts"]
        assert len(parts) == 2
        assert parts[0] == {"labelName": "Admin", "amount": 3}
        assert parts[1] == {"labelName": "User", "amount": 5}

    def test_empty_df_returns_empty(self):
        client = Mock()
        api = UnitAPI(client)
        df = pd.DataFrame()
        result = api.enrich_units_with_label_names(df)
        assert result.empty

    def test_missing_label_uses_unknown(self):
        client = Mock()
        api = UnitAPI(client)
        df = pd.DataFrame({
            "id": [1],
            "name": ["Unit A"],
            "unitParts": [[{"label": None, "amount": 1}]],
        })
        result = api.enrich_units_with_label_names(df)
        parts = result.iloc[0]["unitParts"]
        assert parts[0]["labelName"] == "Unknown"

    def test_non_list_unitparts_returns_empty(self):
        client = Mock()
        api = UnitAPI(client)
        df = pd.DataFrame({
            "id": [1],
            "name": ["Unit A"],
            "unitParts": ["not a list"],
        })
        result = api.enrich_units_with_label_names(df)
        assert result.iloc[0]["unitParts"] == []


class TestUnitAPIExists:
    """Test UnitAPI.unit_exists"""

    def test_case_insensitive(self):
        client = Mock()
        client.get.return_value = [
            {"id": 1, "name": "Unit A", "description": "D"},
        ]
        api = UnitAPI(client)
        assert api.unit_exists(1, "unit a") is True
        assert api.unit_exists(1, "UNIT A") is True

    def test_api_error_returns_false(self):
        client = Mock()
        client.get.side_effect = GroupAlarmAPIError(500, "Error")
        api = UnitAPI(client)
        assert api.unit_exists(1, "test") is False


class TestUnitAPICreate:
    """Test UnitAPI.create_unit logic"""

    def test_empty_description_allowed(self):
        client = Mock()
        client.get.return_value = []
        client.post.return_value = {"id": 99, "name": "U1"}
        api = UnitAPI(client)
        result = api.create_unit(org_id=1, name="U1")
        assert result["id"] == 99

    def test_existing_unit_returns_none(self):
        client = Mock()
        client.get.return_value = [{"id": 1, "name": "Existing"}]
        api = UnitAPI(client)
        result = api.create_unit(org_id=1, name="Existing")
        assert result is None

    def test_label_ids_converted_to_unit_parts(self):
        client = Mock()
        client.get.return_value = []
        client.post.return_value = {"id": 99}
        api = UnitAPI(client)
        api.create_unit(org_id=1, name="U1", label_ids=[10, 20])
        payload = client.post.call_args[1]["json_data"]
        assert payload["unitParts"] == [
            {"labelID": 10, "amount": 1},
            {"labelID": 20, "amount": 1},
        ]

    def test_unit_parts_used_directly(self):
        client = Mock()
        client.get.return_value = []
        client.post.return_value = {"id": 99}
        api = UnitAPI(client)
        parts = [{"labelID": 5, "amount": 3}]
        api.create_unit(org_id=1, name="U1", unit_parts=parts)
        payload = client.post.call_args[1]["json_data"]
        assert payload["unitParts"] == parts

    def test_optional_fields_in_payload(self):
        client = Mock()
        client.get.return_value = []
        client.post.return_value = {"id": 99}
        api = UnitAPI(client)
        api.create_unit(
            org_id=1, name="U1", shortname="u1",
            category_id=5, is_locked=True,
        )
        payload = client.post.call_args[1]["json_data"]
        assert payload["shortname"] == "u1"
        assert payload["categoryID"] == 5
        assert payload["isLocked"] is True


class TestUnitAPICreateFromDf:
    """Test UnitAPI.create_units_from_df"""

    def test_empty_df_returns_empty(self):
        client = Mock()
        api = UnitAPI(client)
        result = api.create_units_from_df(1, pd.DataFrame())
        assert result == []

    def test_missing_name_column_raises(self):
        client = Mock()
        api = UnitAPI(client)
        df = pd.DataFrame({"foo": ["bar"]})
        with pytest.raises(ValidationError, match="name"):
            api.create_units_from_df(1, df)

    def test_json_import_resolves_labels(self):
        client = Mock()
        client.get.return_value = []  # no existing units
        client.post.return_value = {"id": 99, "name": "U1"}

        label_api = Mock()
        label_api.get_label_id_by_name.return_value = 42

        api = UnitAPI(client)
        df = pd.DataFrame({
            "name": ["U1"],
            "unitParts": [json.dumps([{"labelName": "Admin", "amount": 2}])],
        })
        result = api.create_units_from_df(1, df, label_api=label_api, is_json_import=True)
        assert len(result) == 1

    def test_csv_import_resolves_label_names(self):
        client = Mock()
        client.get.return_value = []
        client.post.return_value = {"id": 99, "name": "U1"}

        label_api = Mock()
        label_api.get_label_id_by_name.return_value = 10

        api = UnitAPI(client)
        df = pd.DataFrame({
            "name": ["U1"],
            "labelNames": ["Admin|User"],
        })
        result = api.create_units_from_df(1, df, label_api=label_api, is_json_import=False)
        assert len(result) == 1

    def test_skips_empty_name_rows(self):
        client = Mock()
        client.get.return_value = []
        client.post.return_value = {"id": 99, "name": "U1"}
        api = UnitAPI(client)
        df = pd.DataFrame({
            "name": ["U1", float("nan")],
        })
        result = api.create_units_from_df(1, df)
        # Only one valid row
        assert client.post.call_count == 1


# ---------------------------------------------------------------------------
# UserAPI
# ---------------------------------------------------------------------------
class TestUserAPIGetAllUsers:
    """Test UserAPI.get_all_users"""

    def test_drops_unnecessary_columns(self):
        client = Mock()
        client.get.return_value = [
            {
                "id": 1, "name": "John", "surname": "Doe",
                "email": "j@t.com", "avatarURL": "http://...",
                "availableStatus": True, "editable": True,
            },
        ]
        api = UserAPI(client)
        df = api.get_all_users(1)
        assert "avatarURL" not in df.columns
        assert "availableStatus" not in df.columns
        assert "editable" not in df.columns
        assert "name" in df.columns

    def test_api_error_propagates(self):
        client = Mock()
        client.get.side_effect = GroupAlarmAPIError(500, "Error")
        api = UserAPI(client)
        with pytest.raises(GroupAlarmAPIError):
            api.get_all_users(1)


class TestUserAPIGetUser:
    """Test UserAPI.get_user"""

    def test_returns_user_dict(self):
        client = Mock()
        client.get.return_value = {"id": 1, "name": "John"}
        api = UserAPI(client)
        result = api.get_user(1, 1)
        assert result["name"] == "John"

    def test_api_error_propagates(self):
        client = Mock()
        client.get.side_effect = GroupAlarmAPIError(404, "Not Found")
        api = UserAPI(client)
        with pytest.raises(GroupAlarmAPIError):
            api.get_user(1, 999)


class TestUserAPIGSM:
    """Test UserAPI.get_user_gsm_numbers"""

    def test_gsm_list_converted_to_string(self):
        client = Mock()
        client.get.return_value = [
            {"gsm": [0, 1, 7, 6], "name": "Mobile"},
        ]
        api = UserAPI(client)
        df = api.get_user_gsm_numbers(1, 1)
        assert df.iloc[0]["gsm"] == "0176"

    def test_gsm_string_kept_as_is(self):
        client = Mock()
        client.get.return_value = [
            {"gsm": "+49123", "name": "Mobile"},
        ]
        api = UserAPI(client)
        df = api.get_user_gsm_numbers(1, 1)
        assert df.iloc[0]["gsm"] == "+49123"

    def test_no_gsm_returns_empty_df(self):
        client = Mock()
        client.get.return_value = []
        api = UserAPI(client)
        df = api.get_user_gsm_numbers(1, 1)
        assert df.empty
        assert list(df.columns) == ["user_id", "name", "gsm"]

    def test_none_gsm_skipped(self):
        client = Mock()
        client.get.return_value = [
            {"gsm": None, "name": "Mobile"},
        ]
        api = UserAPI(client)
        df = api.get_user_gsm_numbers(1, 1)
        # None gsm: str(None) -> "None" which is truthy but gsm_number check
        # actually the code converts None -> str(None) = "None", but the condition
        # `if gsm_number:` is True for "None", however gsm is None so the else
        # branch sets gsm_number = None, and `if gsm_number:` is False
        assert df.empty


class TestUserAPIInvite:
    """Test UserAPI.invite_user"""

    def test_sends_correct_payload(self):
        client = Mock()
        client.post.return_value = {"status": "ok"}
        api = UserAPI(client)
        user_data = {"name": "New User", "email": "new@test.com"}
        result = api.invite_user(1, user_data)
        assert result == {"status": "ok"}
        payload = client.post.call_args[1]["json_data"]
        assert payload["organization"] == 1
        assert payload["users"] == [user_data]

    def test_api_error_propagates(self):
        client = Mock()
        client.post.side_effect = GroupAlarmAPIError(400, "Bad Request")
        api = UserAPI(client)
        with pytest.raises(GroupAlarmAPIError):
            api.invite_user(1, {"name": "Test"})
