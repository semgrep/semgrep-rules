import { useState } from "react";
import styled from "styled-components";

const PolicyColumn = ({
  group,
  deck,
}) => {
  const [actionsExpanded, setActionsExpanded] = useState<boolean>(false);
  const [columnRef, setColumnRef] = useState<HTMLElement | null>(null);
  return (
    <ColumnContainer>
      <ColumnHeader>
        <Button
          small
          minimal
          onClick={() => {
            // ruleid:calling-set-state-on-current-state
            setActionsExpanded(actionsExpanded);
          }}
          intent={actionsExpanded ? Intent.PRIMARY : Intent.NONE}
        >
          <FontAwesomeIcon icon={faBell} />
        </Button>
        <Button
          small
          minimal
          onClick={() => {
            // ok
            setActionsExpanded(!actionsExpanded);
          }}
          intent={actionsExpanded ? Intent.PRIMARY : Intent.NONE}
        >
          <FontAwesomeIcon icon={faBell} />
        </Button>
      </ColumnHeader>
    </ColumnContainer>
  );
};

export default PolicyColumn;

const ShadowingExample = () => {
  const [actionsExpanded, setActionsExpanded] = useState(false);
  return (
    <div>
      <Button
        onClick={({ actionsExpanded }) => {
          // ok - actionsExpanded is shadowed by the destructured lambda parameter
          setActionsExpanded(actionsExpanded);
        }}
      />
      <Button
        onClick={(actionsExpanded) => {
          // ok - actionsExpanded is shadowed by the lambda parameter
          setActionsExpanded(actionsExpanded);
        }}
      />
      <Button
        onClick={([actionsExpanded]) => {
          // ok - actionsExpanded is shadowed by the array-destructured lambda parameter
          setActionsExpanded(actionsExpanded);
        }}
      />
      <Button
        onClick={({ actionsExpanded, other }) => {
          // ok - actionsExpanded is shadowed by the destructured lambda parameter
          setActionsExpanded(actionsExpanded);
        }}
      />
      <Button
        onClick={({ target }) => {
          // ruleid:calling-set-state-on-current-state
          setActionsExpanded(actionsExpanded);
        }}
      />
      <Button
        onClick={() => {
          // ruleid:calling-set-state-on-current-state
          setActionsExpanded(actionsExpanded);
        }}
      />
      <Button
        onClick={() => {
          // ok
          setActionsExpanded(!actionsExpanded);
        }}
      />
    </div>
  );
};
